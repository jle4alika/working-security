"""Правила пробного модуля. Набор расширенных кодов совпадает с gate модулей."""

from __future__ import annotations

from datetime import datetime

from common.exceptions.errors import AppError

# Держать равным `module_access.EXTENDED_CODES` (проверка в unit-тесте).
EXTENDED_TRIAL_CODES = frozenset({"M18", "M19", "M20", "M21"})


def select_trial_module_code(
    code: str,
    *,
    trial_ends_at: datetime | None,
    now: datetime,
    already_selected: str | None,
    is_extended: bool,
    module_exists: bool,
) -> str:
    if trial_ends_at is None:
        raise AppError("Пробный период не активен")
    if trial_ends_at < now:
        raise AppError("Пробный период истёк")
    if already_selected:
        raise AppError("Модуль уже выбран")
    normalized = code.strip().upper()
    if is_extended or normalized in EXTENDED_TRIAL_CODES:
        raise AppError("Расширенные модули недоступны на пробном периоде")
    if not module_exists:
        raise AppError("Неизвестный модуль")
    return normalized
