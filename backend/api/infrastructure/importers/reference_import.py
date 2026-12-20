"""Разбор файла admin-импорта справочников. Демо-парсеры принимают только JSON."""

from __future__ import annotations

import json
from typing import Any

from common.exceptions.errors import AppError
from domain.imports.reference_kinds import DEMO_JSON_KINDS


def parse_reference_import_file(
    *,
    kind: str,
    filename: str,
    content: bytes,
) -> Any:
    if not content:
        raise AppError("Файл пуст")
    name = (filename or "").lower()
    if kind in DEMO_JSON_KINDS:
        if name and not name.endswith(".json"):
            raise AppError("Для демо-парсера нужен файл .json")
        try:
            return json.loads(content.decode("utf-8"))
        except (UnicodeDecodeError, json.JSONDecodeError) as exc:
            raise AppError("Не удалось разобрать JSON") from exc
    if name.endswith(".json"):
        try:
            return json.loads(content.decode("utf-8"))
        except (UnicodeDecodeError, json.JSONDecodeError) as exc:
            raise AppError("Не удалось разобрать JSON") from exc
    return {"_unparsed": True, "filename": filename}
