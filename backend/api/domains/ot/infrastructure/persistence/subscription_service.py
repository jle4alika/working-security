"""Чтение подписки и пробный период. Оплата — `BillingApplication`."""

from __future__ import annotations

import uuid
from datetime import UTC, datetime, timedelta
from typing import Any

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from application.billing.ports import AbstractSubscriptionService
from domain.billing.policies import EXTENDED_TRIAL_CODES, select_trial_module_code
from domains.ot.infrastructure.models import (
    ModuleDefinitionModel,
    SubscriptionModel,
    TrialEntitlementModel,
)
from domains.ot.infrastructure.persistence.subscription_expiry import expire_subscription_if_needed


def _trial_started(trial: TrialEntitlementModel) -> dict[str, Any]:
    return {"trial_ends_at": trial.ends_at.isoformat(), "days": 14}


class SubscriptionService(AbstractSubscriptionService):
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def subscription_view(self, user_id: uuid.UUID) -> dict[str, Any]:
        now = datetime.now(UTC).replace(tzinfo=None)
        sub = (
            await self._session.execute(
                select(SubscriptionModel).where(SubscriptionModel.user_id == user_id)
            )
        ).scalar_one_or_none()
        sub = await expire_subscription_if_needed(self._session, sub)
        trial = (
            await self._session.execute(
                select(TrialEntitlementModel).where(TrialEntitlementModel.user_id == user_id)
            )
        ).scalar_one_or_none()
        trial_active = bool(
            trial and trial.ends_at >= now and sub and sub.status in {"trial", "pending_activation"}
        )
        return {
            "status": sub.status if sub else "none",
            "tariff_code": sub.tariff_code if sub else None,
            "pending_tariff_code": sub.pending_tariff_code if sub else None,
            "billing_period": sub.billing_period if sub else None,
            "period_end": sub.period_end.isoformat() if sub and sub.period_end else None,
            "trial_ends_at": trial.ends_at.isoformat() if trial else None,
            "trial_selected_module": trial.selected_module_code if trial else None,
            "trial_active": trial_active,
        }

    async def start_trial(self, user_id: uuid.UUID) -> dict[str, Any]:
        now = datetime.now(UTC).replace(tzinfo=None)
        existing = await self._lock_trial(user_id)
        if existing:
            return _trial_started(existing)
        existing_sub = (
            await self._session.execute(
                select(SubscriptionModel).where(SubscriptionModel.user_id == user_id)
            )
        ).scalar_one_or_none()
        trial = TrialEntitlementModel(
            user_id=user_id, started_at=now, ends_at=now + timedelta(days=14)
        )
        self._session.add(trial)
        if not existing_sub:
            self._session.add(
                SubscriptionModel(user_id=user_id, tariff_code="trial", status="trial")
            )
        try:
            await self._session.commit()
        except IntegrityError:
            # Строки ещё не было: второй параллельный старт упирается в unique(user_id).
            await self._session.rollback()
            created = await self._lock_trial(user_id)
            if created is None:
                raise
            return _trial_started(created)
        return _trial_started(trial)

    async def select_trial_module(self, user_id: uuid.UUID, module_code: str) -> dict[str, str]:
        trial = await self._lock_trial(user_id)
        now = datetime.now(UTC).replace(tzinfo=None)
        normalized = module_code.strip().upper()
        is_extended = normalized in EXTENDED_TRIAL_CODES
        module_exists = False
        if (
            trial is not None
            and trial.ends_at >= now
            and not trial.selected_module_code
            and not is_extended
        ):
            module = (
                await self._session.execute(
                    select(ModuleDefinitionModel).where(ModuleDefinitionModel.code == normalized)
                )
            ).scalar_one_or_none()
            module_exists = module is not None
        code = select_trial_module_code(
            module_code,
            trial_ends_at=None if trial is None else trial.ends_at,
            now=now,
            already_selected=None if trial is None else trial.selected_module_code,
            is_extended=is_extended,
            module_exists=module_exists,
        )
        assert trial is not None
        trial.selected_module_code = code
        await self._session.commit()
        return {"selected_module_code": trial.selected_module_code}

    async def _lock_trial(self, user_id: uuid.UUID) -> TrialEntitlementModel | None:
        """Блокировка существующей строки trial. Нет строки — блокировки нет."""
        return (
            await self._session.execute(
                select(TrialEntitlementModel)
                .where(TrialEntitlementModel.user_id == user_id)
                .with_for_update()
            )
        ).scalar_one_or_none()
