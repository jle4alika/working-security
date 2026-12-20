"""Контроль доступа к модулям по подписке и пробному периоду (persistence)."""

from __future__ import annotations

import uuid
from datetime import UTC, datetime

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from common.exceptions.errors import ForbiddenError
from domains.ot.infrastructure.models import (
    ModuleDefinitionModel,
    SubscriptionModel,
    TariffModuleAccessModel,
    TariffPlanModel,
    TrialEntitlementModel,
)
from domains.ot.infrastructure.persistence.subscription_expiry import expire_subscription_if_needed

EXTENDED_CODES = {"M18", "M19", "M20", "M21"}
TRIAL_BASE = {"M05", "M15"}


class ModuleAccessService:
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def can_use_module(self, user_id: uuid.UUID, module_code: str) -> bool:
        sub = await self._get_subscription(user_id)
        sub = await expire_subscription_if_needed(self._session, sub)
        if sub and sub.status == "expired":
            return False
        tariff_for_extended = sub.tariff_code if sub and sub.status == "active" else ""
        if module_code in EXTENDED_CODES:
            if not await self._has_extended_tariff(tariff_for_extended):
                return False
        if sub and sub.status == "active":
            return await self._tariff_allows(sub.tariff_code, module_code)
        trial = await self._get_trial(user_id)
        if trial and trial.ends_at >= datetime.now(UTC).replace(tzinfo=None):
            if module_code in TRIAL_BASE:
                return True
            return trial.selected_module_code == module_code
        return False

    async def ensure_module(self, user_id: uuid.UUID, module_code: str) -> None:
        if not await self.can_use_module(user_id, module_code):
            raise ForbiddenError("Модуль недоступен по текущей подписке")

    async def _get_subscription(self, user_id: uuid.UUID) -> SubscriptionModel | None:
        r = await self._session.execute(
            select(SubscriptionModel).where(SubscriptionModel.user_id == user_id)
        )
        return r.scalar_one_or_none()

    async def _get_trial(self, user_id: uuid.UUID) -> TrialEntitlementModel | None:
        r = await self._session.execute(
            select(TrialEntitlementModel).where(TrialEntitlementModel.user_id == user_id)
        )
        return r.scalar_one_or_none()

    async def _has_extended_tariff(self, tariff_code: str) -> bool:
        if not tariff_code:
            return False
        r = await self._session.execute(
            select(TariffPlanModel).where(TariffPlanModel.code == tariff_code)
        )
        plan = r.scalar_one_or_none()
        return bool(plan and plan.includes_extended_modules)

    async def _tariff_allows(self, tariff_code: str, module_code: str) -> bool:
        r = await self._session.execute(
            select(ModuleDefinitionModel).where(ModuleDefinitionModel.code == module_code)
        )
        mod = r.scalar_one_or_none()
        if not mod:
            return False
        r2 = await self._session.execute(
            select(TariffPlanModel).where(TariffPlanModel.code == tariff_code)
        )
        plan = r2.scalar_one_or_none()
        if not plan:
            return False
        r3 = await self._session.execute(
            select(TariffModuleAccessModel).where(
                TariffModuleAccessModel.tariff_plan_id == plan.id,
                TariffModuleAccessModel.module_id == mod.id,
                TariffModuleAccessModel.enabled.is_(True),
            )
        )
        return r3.scalar_one_or_none() is not None
