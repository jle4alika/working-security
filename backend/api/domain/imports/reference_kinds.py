"""Реестр kind admin-импорта приложений Б/Г. Неизвестный kind — не этот модуль, а 404 снаружи."""

from __future__ import annotations

from common.exceptions.errors import NotFoundError

REFERENCE_IMPORT_KINDS: frozenset[str] = frozenset(
    {
        "appendix_g_employees",
        "appendix_g_training_programs",
        "appendix_g_medical_factors",
        "appendix_g_ppe_etn",
        "appendix_g_exam_questions",
        "appendix_b_forms_manifest",
    }
)

# Демо-парсеры JSON без файлов заказчика. Остальные kind ждут утверждённые схемы.
DEMO_JSON_KINDS: frozenset[str] = frozenset(
    {
        "appendix_g_employees",
        "appendix_g_exam_questions",
    }
)


def resolve_reference_import_kind(kind: str) -> str:
    normalized = kind.strip().lower()
    if normalized not in REFERENCE_IMPORT_KINDS:
        raise NotFoundError("Тип импорта справочника не найден")
    return normalized
