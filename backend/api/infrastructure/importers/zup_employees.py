"""Импорт реестра работников из 1С:ЗУП (Excel/XML/CSV) — минимальный CSV §8.2."""

from __future__ import annotations

import csv
import io
import re

_CSV_HEADER_ALIASES: dict[str, tuple[str, ...]] = {
    "full_name": (
        "full_name",
        "fio",
        "фио",
        "сотрудник",
        "работник",
        "fullname",
    ),
    "position_title": (
        "position_title",
        "position",
        "должность",
    ),
    "tab_number": (
        "tab_number",
        "табельный",
        "табельный_номер",
        "таб_номер",
    ),
    "department_name": (
        "department_name",
        "department",
        "подразделение",
        "отдел",
    ),
    "birth_date": (
        "birth_date",
        "birthdate",
        "дата_рождения",
        "др",
    ),
}


def _normalize_key(name: str) -> str:
    return re.sub(r"[\s\-]+", "_", name.strip().lower())


_ALIAS_TO_FIELD: dict[str, str] = {}
for canonical, aliases in _CSV_HEADER_ALIASES.items():
    for alias in aliases:
        _ALIAS_TO_FIELD[_normalize_key(alias)] = canonical


def _canonical_header(raw: str) -> str:
    return _ALIAS_TO_FIELD.get(_normalize_key(raw), _normalize_key(raw))


def _parse_simple_csv(content: bytes) -> list[dict]:
    text = content.decode("utf-8-sig").strip()
    if not text:
        return []
    reader = csv.DictReader(io.StringIO(text))
    employees: list[dict] = []
    for raw_row in reader:
        row: dict[str, str] = {}
        for header, value in raw_row.items():
            if header is None:
                continue
            key = _canonical_header(header)
            cell = (value or "").strip()
            if cell:
                row[key] = cell
        full_name = row.get("full_name", "")
        if not full_name and any(k in row for k in ("фамилия", "last_name", "lastname")):
            parts = [
                row.get("фамилия") or row.get("last_name") or row.get("lastname") or "",
                row.get("имя") or row.get("first_name") or row.get("firstname") or "",
                row.get("отчество") or row.get("middle_name") or row.get("middlename") or "",
            ]
            full_name = " ".join(p for p in parts if p).strip()
        if not full_name:
            continue
        emp: dict[str, str] = {"full_name": full_name}
        if row.get("position_title"):
            emp["position_title"] = row["position_title"]
        if row.get("tab_number"):
            emp["tab_number"] = row["tab_number"]
        if row.get("department_name"):
            emp["department_name"] = row["department_name"]
        if row.get("birth_date"):
            emp["birth_date"] = row["birth_date"]
        employees.append(emp)
    return employees


def parse_employees_1c(content: bytes, *, source_type: str = "1c_zup") -> dict:
    """Нормализованные строки; Excel/XML — позже, CSV поддержан."""
    if not content:
        return {
            "employees": [],
            "source_type": source_type,
            "note": "empty",
        }
    stripped = content.lstrip()
    if (
        source_type in ("1c_zup", "excel", "csv")
        or stripped.startswith(b"\xef\xbb\xbf")
        or b"," in content[:512]
    ):
        try:
            employees = _parse_simple_csv(content)
            if employees:
                return {
                    "employees": employees,
                    "source_type": source_type,
                    "format": "csv",
                }
        except UnicodeDecodeError:
            pass
    return {
        "employees": [],
        "source_type": source_type,
        "note": "unsupported_or_empty",
    }
