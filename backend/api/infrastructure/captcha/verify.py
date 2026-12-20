"""Проверка captcha (заглушка до внешнего виджета / Redis-challenge)."""

from __future__ import annotations

import threading

from common.exceptions.errors import AppError
from core.config import settings

_used_tokens: set[str] = set()
_lock = threading.Lock()


def require_valid_captcha(token: str) -> None:
    if not settings.CAPTCHA_ENABLED:
        return
    value = (token or "").strip()
    if not value:
        raise AppError("Требуется captcha")
    if value != settings.CAPTCHA_STUB_TOKEN:
        raise AppError("Неверная captcha")
    with _lock:
        if value in _used_tokens:
            raise AppError("Captcha уже использована")
        _used_tokens.add(value)


def reset_captcha_store_for_tests() -> None:
    """Только тесты: очистить одноразовые токены."""
    with _lock:
        _used_tokens.clear()
