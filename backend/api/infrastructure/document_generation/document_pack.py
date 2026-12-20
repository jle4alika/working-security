"""Контекст сборки ZIP М04 (без бизнес-правил в zip_builder)."""

from __future__ import annotations

from typing import Any
from uuid import UUID

QUESTIONNAIRE_SHEETS = ("general", "employees", "responsible", "dangerous_works")

# Обязательные поля по листам (остальные пустые ключи не считаются пробелом).
QUESTIONNAIRE_REQUIRED_FIELDS: dict[str, tuple[str, ...]] = {
    "general": ("org_name", "inn", "address", "head_fio"),
    "employees": ("employee_count",),
    "responsible": ("ot_specialist_fio", "ot_specialist_position"),
    "dangerous_works": (),
}

# Нормативные пути внутри ZIP по коду deliverable (чеклист §7.1 / план М04).
M04_ARCHIVE_PATH_BY_CODE: dict[str, str] = {
    "pack_readme_word": "00_Титул/Титульный_лист.docx",
    "section_suot": "01_СУОТ/О_разделе.docx",
    "section_training": "02_Обучение/О_разделе.docx",
    "section_medical": "03_Медосмотры/О_разделе.docx",
    "section_vaccination": "04_Прививки/О_разделе.docx",
    "section_ppe": "05_СИЗ/О_разделе.docx",
    "section_ppe_input_control": "05_СИЗ/Входной_контроль_инструкция.docx",
    "section_risks": "06_Профриски/О_разделе.docx",
    "section_dangerous_works": "07_Опасные_работы_776н/О_разделе.docx",
    "section_fire": "08_Пожарная_безопасность/О_разделе.docx",
    "section_emergency": "09_ЧС_и_ГО/О_разделе.docx",
}

M04_SECTION_TEMPLATE_CODE = "document_pack.section_word"

PACK_ARTIFACT_CODES = frozenset({"document_pack_zip"})

M04_ZIP_SERVICE_FILES = ("Оглавление.txt", "О пакете.txt")


def expected_m04_archive_paths(*, include_readme_docx: bool = True) -> list[str]:
    """Нормативные пути в ZIP М04 без хардкода сотен файлов (§7 / module_deliverables)."""
    paths: list[str] = list(M04_ZIP_SERVICE_FILES)
    for code, archive_path in M04_ARCHIVE_PATH_BY_CODE.items():
        if code == "pack_readme_word" and not include_readme_docx:
            continue
        if archive_path:
            paths.append(archive_path)
    return sorted(paths)


def build_org_questionnaire_render_context(
    *,
    organization_id: str,
    organization_name: str = "",
    organization_details: dict[str, Any] | None = None,
    questionnaire: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Плоский контекст org + анкета для реестра (плейсхолдеры Word, как documents.render)."""
    details = organization_details if isinstance(organization_details, dict) else {}
    q = questionnaire if isinstance(questionnaire, dict) else {}
    general = q.get("general") if isinstance(q.get("general"), dict) else {}
    org_name = organization_name or str(general.get("org_name") or details.get("legal_name") or "")
    return {
        "organization_id": organization_id,
        "org_name": org_name,
        "inn": str(details.get("inn") or general.get("inn") or ""),
        "address": str(details.get("address") or general.get("address") or ""),
        "head_fio": str(details.get("head_fio") or general.get("head_fio") or ""),
        "questionnaire": q,
        "organization": {
            "id": organization_id,
            "name": org_name,
            "details": details,
        },
    }


def archive_path_for_deliverable(code: str) -> str | None:
    normalized = (code or "").strip()
    if not normalized or normalized in PACK_ARTIFACT_CODES:
        return None
    return M04_ARCHIVE_PATH_BY_CODE.get(normalized, f"99_Прочее/{normalized}.txt")


def _is_empty_value(value: Any) -> bool:
    if value is None:
        return True
    if value == "" or value == [] or value == {}:
        return True
    if isinstance(value, str) and not value.strip():
        return True
    return False


def compute_questionnaire_gaps(sheets: dict[str, Any]) -> list[str]:
    gaps: list[str] = []
    for sheet in QUESTIONNAIRE_SHEETS:
        data = sheets.get(sheet)
        if not isinstance(data, dict):
            gaps.append(f"лист:{sheet}")
            continue
        required = QUESTIONNAIRE_REQUIRED_FIELDS.get(sheet, ())
        for key in required:
            if _is_empty_value(data.get(key)):
                gaps.append(f"{sheet}.{key}")
    return sorted(gaps)


def _placeholder_section_text(
    *,
    code: str,
    title: str,
    questionnaire: dict[str, Any],
) -> str:
    lines = [
        f"Раздел пакета документов: {title}",
        f"Код deliverable: {code}",
        "",
        "Заглушка этапа 1 (полный Word/Excel — по плану plan-m04-polnyj-sostav.md).",
    ]
    sheet_key = {
        "section_dangerous_works": "dangerous_works",
        "section_suot": "general",
    }.get(code)
    if sheet_key and sheet_key in questionnaire:
        lines.append("")
        lines.append(f"Данные анкеты (лист {sheet_key}): подстановка на следующем этапе.")
    return "\n".join(lines) + "\n"


def build_deliverable_stub_context(
    *,
    deliverable_code: str,
    title: str,
    questionnaire: dict[str, Any],
    gaps: list[str],
    organization_id: str,
    pack_title: str,
    org_context: dict[str, Any] | None = None,
) -> dict[str, Any]:
    base = build_org_questionnaire_render_context(
        organization_id=organization_id,
        organization_name=str((org_context or {}).get("name", "")),
        organization_details=(org_context or {}).get("details"),
        questionnaire=questionnaire,
    )
    base.update(
        {
            "deliverable_code": deliverable_code,
            "section_title": title,
            "title": title,
            "gaps": gaps,
            "pack_title": pack_title,
        }
    )
    return base


def build_deliverable_archive_entries(
    *,
    deliverables: list[dict[str, str]],
    questionnaire: dict[str, Any],
    organization_id: str = "",
    gaps: list[str] | None = None,
    include_readme_docx: bool = True,
    pack_title: str = "Пакет документов организации",
    organization: dict[str, Any] | None = None,
) -> dict[str, bytes]:
    """Заглушки разделов: docx через реестр при template_code, иначе .txt."""
    from infrastructure.document_generation import render_document

    gap_list = list(gaps or [])
    files: dict[str, bytes] = {}
    for item in deliverables:
        if not isinstance(item, dict):
            continue
        code = str(item.get("code", "")).strip()
        path = archive_path_for_deliverable(code)
        if path is None:
            continue
        if path.endswith(".docx") and code == "pack_readme_word" and not include_readme_docx:
            continue
        title = str(item.get("title") or code)
        template_code = str(item.get("template_code") or "").strip()
        if path.endswith(".docx") and template_code:
            ctx = build_deliverable_stub_context(
                deliverable_code=code,
                title=title,
                questionnaire=questionnaire,
                gaps=gap_list,
                organization_id=organization_id,
                pack_title=pack_title,
                org_context=organization,
            )
            if code == "pack_readme_word":
                ctx["title"] = pack_title
                ctx["deliverables"] = deliverables
            edition_id = str(item.get("edition_id") or "").strip() or None
            files[path] = render_document(
                template_code,
                edition_id=edition_id,
                organization_id=organization_id or None,
                context=ctx,
            )
            continue
        if path.endswith(".docx"):
            continue
        files[path] = _placeholder_section_text(
            code=code,
            title=title,
            questionnaire=questionnaire,
        ).encode("utf-8")
    return files


def build_document_pack_render_context(
    *,
    deliverables: list[dict[str, str]],
    questionnaire: dict[str, Any],
    gaps: list[str],
    organization_id: UUID,
    include_readme_docx: bool = True,
    organization_name: str = "",
    organization_details: dict[str, Any] | None = None,
) -> dict[str, Any]:
    org_id = str(organization_id)
    ctx = build_org_questionnaire_render_context(
        organization_id=org_id,
        organization_name=organization_name,
        organization_details=organization_details,
        questionnaire=questionnaire,
    )
    ctx.update(
        {
            "deliverables": deliverables,
            "gaps": gaps,
            "include_readme_docx": include_readme_docx,
            "title": "Пакет документов организации",
        }
    )
    return ctx
