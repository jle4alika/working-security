"""Демо-справочник опасностей М10 из ``data/normatives/hazards_m10.json``."""

from __future__ import annotations

import json
from functools import lru_cache
from typing import Any

from common.normatives import normatives_file

_FALLBACK: list[dict[str, str]] = [
    {"code": "HZ-DEMO-001", "title": "ДЕМО: механическая опасность", "category": "mechanical"},
]


@lru_cache(maxsize=1)
def demo_hazards() -> list[dict[str, Any]]:
    path = normatives_file("hazards_m10.json")
    if not path.is_file():
        return list(_FALLBACK)
    try:
        payload = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return list(_FALLBACK)
    rows = payload.get("hazards")
    if not isinstance(rows, list) or not rows:
        return list(_FALLBACK)
    out: list[dict[str, Any]] = []
    for row in rows:
        if isinstance(row, dict) and str(row.get("code") or "").strip():
            out.append(row)
    return out or list(_FALLBACK)


def lookup_demo_hazard(code: str) -> dict[str, Any] | None:
    normalized = (code or "").strip().lower()
    if not normalized:
        return None
    for row in demo_hazards():
        if str(row.get("code", "")).strip().lower() == normalized:
            return row
    return None
