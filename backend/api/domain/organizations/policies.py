"""Лимит организаций по тарифу. Число и предел приходят снаружи, SQL здесь нет."""

from __future__ import annotations

from common.exceptions.errors import ForbiddenError

# Пока в каталоге тарифов нет кода trial — одна активная org (docs `05`, R-003).
TRIAL_ORG_LIMIT = 1


def ensure_within_org_limit(*, active_count: int, limit: int | None) -> None:
    """`limit is None` — без потолка. Иначе активные org не могут достичь предела."""
    if limit is None:
        return
    if active_count >= limit:
        raise ForbiddenError("Достигнут лимит организаций по тарифу")
