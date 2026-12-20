"""Пути к демо-пакету ``data/normatives`` в корне репозитория."""

from __future__ import annotations

from pathlib import Path

_REPO_ROOT = Path(__file__).resolve().parents[3]
NORMATIVES_DIR = _REPO_ROOT / "data" / "normatives"


def normatives_file(name: str) -> Path:
    return NORMATIVES_DIR / name
