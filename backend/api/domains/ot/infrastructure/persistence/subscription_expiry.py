"""Истечение оплаченного периода подписки (status → expired)."""

from __future__ import annotations

from datetime import UTC, datetime

from sqlalchemy.ext.asyncio import AsyncSession

from domains.ot.infrastructure.models import SubscriptionModel


def _now_naive_utc() -> datetime:
    return datetime.now(UTC).replace(tzinfo=None)


def subscription_period_ended(sub: SubscriptionModel, *, now: datetime | None = None) -> bool:
    if sub.status != "active":
        return False
    if sub.period_end is None:
        return False
    ref = now if now is not None else _now_naive_utc()
    return sub.period_end < ref


async def expire_subscription_if_needed(
    session: AsyncSession,
    sub: SubscriptionModel | None,
    *,
    now: datetime | None = None,
) -> SubscriptionModel | None:
    if sub is None:
        return None
    if not subscription_period_ended(sub, now=now):
        return sub
    sub.status = "expired"
    await session.commit()
    return sub
