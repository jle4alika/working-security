"""Пути к файлам шаблонов приложения Б (относительно корня backend/)."""

from __future__ import annotations

from pathlib import Path

# api/infrastructure/document_generation/template_paths.py → backend/
_BACKEND_ROOT = Path(__file__).resolve().parents[3]


def backend_root() -> Path:
    return _BACKEND_ROOT


def resolve_template_path(storage_key: str) -> Path | None:
    """Абсолютный путь к файлу шаблона; `None`, если ключ пустой."""
    key = (storage_key or "").strip().lstrip("/")
    if not key:
        return None
    path = (_BACKEND_ROOT / key).resolve()
    root = _BACKEND_ROOT.resolve()
    if not str(path).startswith(str(root)):
        return None
    return path
