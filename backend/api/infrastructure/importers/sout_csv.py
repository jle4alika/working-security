"""Простой CSV для импорта СОУТ (заглушка схемы §8.2 / М11)."""

from __future__ import annotations

import csv
import io
from pathlib import Path

_BACKEND_ROOT = Path(__file__).resolve().parents[3]
SOUT_IMPORT_STUB_CSV = _BACKEND_ROOT / "fixtures" / "sout_import_stub.csv"


def parse_sout_simple_csv(content: bytes) -> dict:
    """Строки — dict по заголовкам CSV (UTF-8)."""
    text = content.decode("utf-8-sig").strip()
    if not text:
        return {"rows": [], "columns": []}
    reader = csv.DictReader(io.StringIO(text))
    rows = [dict(row) for row in reader]
    columns = list(reader.fieldnames or [])
    return {"rows": rows, "columns": columns}


def coerce_sout_int(value: object) -> int | None:
    if value is None or value == "":
        return None
    try:
        return int(value)
    except (TypeError, ValueError):
        return None


def map_sout_row(raw: dict, column_mapping: dict) -> dict:
    """``column_mapping``: поле рабочего места → имя колонки в строке CSV."""
    out: dict = {}
    for field, source_col in column_mapping.items():
        if not source_col:
            continue
        if source_col in raw:
            out[field] = raw[source_col]
        elif field in raw:
            out[field] = raw[field]
    return out


def load_sout_import_stub_file() -> dict:
    if not SOUT_IMPORT_STUB_CSV.is_file():
        return {"rows": [], "columns": [], "note": "stub_file_missing"}
    return {
        **parse_sout_simple_csv(SOUT_IMPORT_STUB_CSV.read_bytes()),
        "source": str(SOUT_IMPORT_STUB_CSV.name),
    }
