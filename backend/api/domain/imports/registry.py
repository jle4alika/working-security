from __future__ import annotations

from common.exceptions.errors import NotFoundError

# Типы, обслуживаемые через employee_import_jobs (М05).
EMPLOYEE_IMPORT_TYPES: frozenset[str] = frozenset({"zup_employees", "employees_excel"})


def resolve_import_type(import_type: str) -> str:
    normalized = import_type.strip().lower()
    if normalized not in EMPLOYEE_IMPORT_TYPES:
        raise NotFoundError("Тип импорта не найден")
    return normalized
