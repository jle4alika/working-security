"""Парсинг пакетов импорта пункта чек-листа М01 (приложение А)."""

from __future__ import annotations

import csv
import json
from io import StringIO
from typing import Any
from uuid import UUID

from pydantic import BaseModel, Field, ValidationError

from common.exceptions.errors import AppError


class ParsedChecklistRow(BaseModel):
    line: int
    text: str = Field(min_length=1)
    industry_block: str = ""
    edition_id: UUID | None = None
    edition_code: str | None = None
    edition_version: str | None = None
    penalties: dict[str, Any] = Field(default_factory=dict)


class ChecklistImportError(AppError):
    """Ошибка валидации файла импорта; `errors` — построчно."""

    def __init__(self, message: str, *, errors: list[dict[str, Any]] | None = None) -> None:
        self.errors = errors or []
        super().__init__(message)


def _parse_penalties(raw: Any, *, line: int) -> dict[str, Any]:
    if raw is None or raw == "":
        return {}
    if isinstance(raw, dict):
        return raw
    if isinstance(raw, str):
        text = raw.strip()
        if len(text) >= 2 and text[0] == text[-1] and text[0] in "'\"":
            text = text[1:-1].strip()
        if not text:
            return {}
        try:
            parsed = json.loads(text)
        except json.JSONDecodeError as exc:
            raise ChecklistImportError(
                "Ошибки импорта чек-листа",
                errors=[{"line": line, "field": "penalties", "message": "Некорректный JSON"}],
            ) from exc
        if not isinstance(parsed, dict):
            raise ChecklistImportError(
                "Ошибки импорта чек-листа",
                errors=[{"line": line, "field": "penalties", "message": "Ожидается объект JSON"}],
            )
        return parsed
    raise ChecklistImportError(
        "Ошибки импорта чек-листа",
        errors=[{"line": line, "field": "penalties", "message": "Неподдерживаемый тип"}],
    )


def _row_from_mapping(data: dict[str, Any], *, line: int) -> ParsedChecklistRow:
    try:
        edition_raw = data.get("edition_id")
        edition_id = UUID(str(edition_raw)) if edition_raw not in (None, "") else None
    except (ValueError, TypeError) as exc:
        raise ChecklistImportError(
            "Ошибки импорта чек-листа",
            errors=[{"line": line, "field": "edition_id", "message": "Некорректный UUID"}],
        ) from exc
    edition_code = data.get("edition_code")
    edition_version = data.get("edition_version")
    if edition_code is not None:
        edition_code = str(edition_code).strip() or None
    if edition_version is not None:
        edition_version = str(edition_version).strip() or None
    industry = data.get("industry_block", "")
    if industry is None:
        industry = ""
    try:
        return ParsedChecklistRow(
            line=line,
            text=str(data.get("text", "")).strip(),
            industry_block=str(industry).strip(),
            edition_id=edition_id,
            edition_code=edition_code,
            edition_version=edition_version,
            penalties=_parse_penalties(data.get("penalties"), line=line),
        )
    except ValidationError as exc:
        messages = [f"{e['loc'][0]}: {e['msg']}" for e in exc.errors()]
        raise ChecklistImportError(
            "Ошибки импорта чек-листа",
            errors=[{"line": line, "field": "row", "message": "; ".join(messages)}],
        ) from exc


def parse_checklist_json_bytes(
    content: bytes,
    *,
    default_edition_id: UUID | None = None,
) -> list[ParsedChecklistRow]:
    try:
        payload = json.loads(content.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise ChecklistImportError("Файл не является корректным JSON") from exc
    if isinstance(payload, dict) and "items" in payload:
        raw_items = payload["items"]
    elif isinstance(payload, list):
        raw_items = payload
    else:
        raise ChecklistImportError("Ожидается массив пунктов или объект с ключом items")
    if not isinstance(raw_items, list) or not raw_items:
        raise ChecklistImportError("Список пунктов пуст")
    rows: list[ParsedChecklistRow] = []
    for idx, item in enumerate(raw_items, start=1):
        if not isinstance(item, dict):
            raise ChecklistImportError(
                "Ошибки импорта чек-листа",
                errors=[{"line": idx, "field": "row", "message": "Ожидается объект"}],
            )
        row = _row_from_mapping(item, line=idx)
        if row.edition_id is None and default_edition_id is not None:
            row = row.model_copy(update={"edition_id": default_edition_id})
        rows.append(row)
    return rows


def parse_checklist_csv_bytes(
    content: bytes,
    *,
    default_edition_id: UUID | None = None,
) -> list[ParsedChecklistRow]:
    try:
        text = content.decode("utf-8-sig")
    except UnicodeDecodeError as exc:
        raise ChecklistImportError("CSV должен быть в кодировке UTF-8") from exc
    reader = csv.DictReader(StringIO(text))
    if not reader.fieldnames or "text" not in reader.fieldnames:
        raise ChecklistImportError("CSV: обязательная колонка text")
    rows: list[ParsedChecklistRow] = []
    for idx, record in enumerate(reader, start=2):
        row = _row_from_mapping(dict(record), line=idx)
        if row.edition_id is None and default_edition_id is not None:
            row = row.model_copy(update={"edition_id": default_edition_id})
        rows.append(row)
    if not rows:
        raise ChecklistImportError("CSV не содержит строк данных")
    return rows


def parse_checklist_upload(
    content: bytes,
    *,
    filename: str,
    content_type: str | None,
    default_edition_id: UUID | None = None,
) -> list[ParsedChecklistRow]:
    name = (filename or "").lower()
    ctype = (content_type or "").lower()
    if name.endswith(".csv") or "csv" in ctype:
        return parse_checklist_csv_bytes(content, default_edition_id=default_edition_id)
    if name.endswith(".json") or "json" in ctype:
        return parse_checklist_json_bytes(content, default_edition_id=default_edition_id)
    # эвристика по содержимому
    stripped = content.lstrip()
    if stripped.startswith(b"[") or stripped.startswith(b"{"):
        return parse_checklist_json_bytes(content, default_edition_id=default_edition_id)
    return parse_checklist_csv_bytes(content, default_edition_id=default_edition_id)
