"""Подгрузка метаданных и файловых рендереров из `document_templates`."""

from __future__ import annotations

from sqlalchemy import inspect, text
from sqlalchemy.ext.asyncio import AsyncSession

from core.logging import get_logger
from infrastructure.document_generation.docx_template_file import render_docx_from_template_file
from infrastructure.document_generation.registry import (
    RenderFn,
    RenderRequest,
    default_registry,
    file_suffix_for_template,
    mime_type_for_template,
    register_template_metadata,
)
from infrastructure.document_generation.renderer import (
    build_audit_report_sections,
    build_prescription_file_sections,
    build_readme_file_sections,
    builtin_renderer,
)
from infrastructure.document_generation.template_paths import resolve_template_path
from infrastructure.postgres.engine import engine

logger = get_logger(__name__)

# Те же пути, что в seed_catalog.DOCUMENT_TEMPLATES. Каталог БД может быть пустым.
REPO_DOCX_BY_CODE: dict[str, str] = {
    "audit.report_word": "templates/app_b/M01_audit_report.docx",
    "prescriptions.prescription_word": "templates/app_b/M02_prescription.docx",
    "document_pack.readme_word": "templates/app_b/M04_pack_readme.docx",
}


def _extra_sections_for(code: str):
    if code == "audit.report_word":
        return build_audit_report_sections
    if code == "prescriptions.prescription_word":
        return build_prescription_file_sections
    if code == "document_pack.readme_word":
        return build_readme_file_sections
    return None


def register_repo_docx_templates() -> int:
    """Подключает .docx из репозитория, даже если `document_templates` ещё пуст."""
    registered = 0
    for code, storage_key in REPO_DOCX_BY_CODE.items():
        resolved = resolve_template_path(storage_key)
        if resolved is None or not resolved.is_file():
            logger.debug("Шаблон %s: файл %s отсутствует, встроенный рендерер", code, storage_key)
            continue
        default_registry.register(code, make_docx_storage_renderer(code, storage_key))
        registered += 1
        logger.info("Шаблон %s: файл репозитория %s", code, storage_key)
    return registered


def make_docx_storage_renderer(template_code: str, storage_key: str) -> RenderFn:
    fallback = builtin_renderer(template_code)
    extra = _extra_sections_for(template_code)

    def _render(request: RenderRequest) -> bytes:
        resolved = resolve_template_path(storage_key)
        if resolved is None or not resolved.is_file():
            logger.warning(
                "Шаблон %s: файл %s не найден, встроенный рендерер",
                template_code,
                storage_key,
            )
            if fallback is not None:
                return fallback(request)  # type: ignore[operator]
            raise RuntimeError(f"Нет рендерера для {template_code}")
        return render_docx_from_template_file(
            resolved,
            request,
            extra_sections=extra,
        )

    return _render


def register_template_from_db_row(template_code: str, storage_key: str) -> None:
    code = (template_code or "").strip()
    if not code:
        return
    register_template_metadata(
        code,
        mime_type=mime_type_for_template(code),
        suffix=file_suffix_for_template(code),
    )
    sk = (storage_key or "").strip()
    if not sk:
        logger.debug("Шаблон %s: пустой storage_key, встроенный рендерер", code)
        return
    if not sk.lower().endswith(".docx"):
        logger.debug("Шаблон %s: storage_key не .docx, только метаданные", code)
        return
    default_registry.register(code, make_docx_storage_renderer(code, sk))
    logger.info("Шаблон %s: зарегистрирован файловый рендерер %s", code, sk)


async def bootstrap_template_metadata_from_db(session: AsyncSession) -> int:
    """
    Регистрирует mime/suffix и файловые рендереры для кодов из БД.

    Пустой `storage_key` — встроенный рендерер (без перерегистрации).
    Таблица отсутствует или пуста — без ошибки.
    """

    async with engine.connect() as conn:
        has_table = await conn.run_sync(
            lambda sync_conn: inspect(sync_conn).has_table("document_templates")
        )
    if not has_table:
        logger.debug("document_templates: таблица отсутствует, пропуск bootstrap")
        return 0

    result = await session.execute(
        text("SELECT template_code, storage_key FROM document_templates")
    )
    rows = result.all()
    if not rows:
        logger.debug("document_templates: нет строк, пропуск bootstrap")
        return 0

    for code_raw, storage_raw in rows:
        register_template_from_db_row(str(code_raw or ""), str(storage_raw or ""))

    return len(rows)


async def try_bootstrap_template_metadata_from_db() -> None:
    """Вызов при старте приложения; сбой БД не блокирует подъём."""

    from infrastructure.postgres.session import session_maker

    try:
        async with session_maker() as session:
            count = await bootstrap_template_metadata_from_db(session)
    except Exception as exc:
        logger.debug("Загрузка шаблонов из БД пропущена: %s", exc)
        return

    if count:
        logger.info("Метаданные шаблонов из БД: %d записей", count)
