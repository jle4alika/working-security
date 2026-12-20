"""Оплата и webhook. Чтение подписки — `SubscriptionService`."""

from __future__ import annotations

import uuid
from collections.abc import Awaitable, Callable
from datetime import UTC, datetime, timedelta
from typing import Any

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from common.exceptions.errors import AppError, ForbiddenError
from common.ports.payments import AbstractPaymentGateway
from application.billing.ports import AbstractBillingService
from domains.ot.infrastructure.models import PaymentModel, SubscriptionModel, TariffPlanModel
from infrastructure.rabbitmq.events_publisher import publish_api_event
from infrastructure.rabbitmq.queue_names import QUEUE_SUBSCRIPTION_ACTIVATED
from core.logging import get_logger

logger = get_logger(__name__)

EventPublisher = Callable[[str, dict[str, Any]], Awaitable[None]]


class BillingApplication(AbstractBillingService):
    def __init__(
        self,
        session: AsyncSession,
        payment_gateway: AbstractPaymentGateway,
        *,
        return_url: str,
        publish_event: EventPublisher | None = None,
    ) -> None:
        self._session = session
        self._gateway = payment_gateway
        self._return_url = return_url
        self._publish = publish_event or publish_api_event

    async def resolve_tariff_amount(self, tariff_code: str, billing_period: str) -> int:
        plan = (
            await self._session.execute(
                select(TariffPlanModel).where(TariffPlanModel.code == tariff_code)
            )
        ).scalar_one_or_none()
        if not plan:
            raise AppError("Неизвестный тариф")
        if billing_period == "year":
            return plan.yearly_price
        return plan.monthly_price

    async def create_payment(
        self,
        user_id: uuid.UUID,
        *,
        tariff_code: str,
        billing_period: str,
    ) -> dict[str, str]:
        amount = await self.resolve_tariff_amount(tariff_code, billing_period)
        idempotence_key = str(uuid.uuid4())
        metadata = {
            "user_id": str(user_id),
            "tariff_code": tariff_code,
            "billing_period": billing_period,
        }
        creation = await self._gateway.create_payment(
            amount_kopecks=amount,
            description=f"Подписка {tariff_code} ({billing_period})",
            metadata=metadata,
            idempotence_key=idempotence_key,
            return_url=self._return_url,
        )
        self._session.add(
            PaymentModel(
                user_id=user_id,
                external_id=creation.external_id,
                amount=amount,
                status=creation.status,
                tariff_code=tariff_code,
                billing_period=billing_period,
            )
        )
        await self._ensure_subscription(user_id)
        sub = await self._get_subscription(user_id)
        if sub:
            sub.pending_tariff_code = tariff_code
            sub.billing_period = billing_period
            if sub.status not in {"active"}:
                sub.status = "pending_activation"
        await self._session.commit()
        return {
            "payment_id": creation.external_id,
            "payment_url": creation.confirmation_url,
        }

    async def handle_yookassa_webhook(self, payload: dict[str, Any]) -> dict[str, str]:
        obj = payload.get("object") or payload
        external_id = obj.get("id")
        if not external_id:
            raise AppError("Некорректное уведомление ЮKassa")
        status = obj.get("status", "")
        if payload.get("event") not in (None, "payment.succeeded") and status != "succeeded":
            return {"status": "ignored", "reason": "event"}

        pay = await self._get_payment_for_update(external_id)
        if not pay:
            logger.warning("Webhook: платёж %s не найден в БД", external_id)
            return {"status": "ignored", "reason": "unknown_payment"}

        if pay.status == "succeeded":
            sub = await self._get_subscription(pay.user_id)
            return {
                "status": "already_completed",
                "pending_tariff": sub.pending_tariff_code if sub else pay.tariff_code,
            }

        if status and status != "succeeded":
            pay.status = status
            await self._session.commit()
            return {"status": status}

        result = await self._apply_successful_payment(pay)
        await self._session.commit()
        if result.get("activated"):
            await self._emit_subscription_activated(pay.user_id, result)
        return {"status": "succeeded", **result}

    async def complete_mock_payment(
        self, external_id: str, *, user_id: uuid.UUID | None = None
    ) -> dict[str, Any]:
        pay = await self._get_payment_for_update(external_id)
        if not pay:
            raise AppError("Платёж не найден")
        if user_id is not None and pay.user_id != user_id:
            raise ForbiddenError("Платёж недоступен")
        if pay.status == "succeeded":
            sub = await self._get_subscription(pay.user_id)
            return {
                "status": "already_completed",
                "pending_tariff": sub.pending_tariff_code if sub else pay.tariff_code,
            }
        result = await self._apply_successful_payment(pay)
        await self._session.commit()
        return {"status": "succeeded", **result}

    async def activate_pending(self, user_id: uuid.UUID) -> dict[str, str]:
        sub = await self._get_subscription(user_id)
        if not sub or not sub.pending_tariff_code:
            raise AppError("Нет ожидающего тарифа")
        sub.tariff_code = sub.pending_tariff_code
        sub.status = "active"
        sub.pending_tariff_code = None
        now = datetime.now(UTC).replace(tzinfo=None)
        sub.period_start = now
        sub.period_end = self._period_end(now, sub.billing_period)
        await self._session.commit()
        await self._emit_subscription_activated(
            user_id,
            {"tariff_code": sub.tariff_code, "status": sub.status},
        )
        return {"tariff_code": sub.tariff_code, "status": sub.status}

    async def activate_subscription(
        self,
        user_id: uuid.UUID,
        *,
        tariff_code: str,
        billing_period: str,
    ) -> SubscriptionModel:
        sub = await self._get_subscription(user_id)
        if not sub:
            sub = SubscriptionModel(user_id=user_id, tariff_code=tariff_code, status="active")
            self._session.add(sub)
        else:
            sub.tariff_code = tariff_code
            sub.status = "active"
            sub.pending_tariff_code = None
        sub.billing_period = billing_period
        now = datetime.now(UTC).replace(tzinfo=None)
        sub.period_start = now
        sub.period_end = self._period_end(now, billing_period)
        await self._session.commit()
        await self._emit_subscription_activated(
            user_id,
            {"tariff_code": tariff_code, "status": "active"},
        )
        return sub

    async def upgrade_tariff(self, user_id: uuid.UUID, new_tariff_code: str) -> dict[str, str]:
        sub = await self._get_subscription(user_id)
        if not sub or sub.status != "active":
            raise AppError("Нет активной оплаченной подписки")
        current = (
            await self._session.execute(
                select(TariffPlanModel).where(TariffPlanModel.code == sub.tariff_code)
            )
        ).scalar_one_or_none()
        new_plan = (
            await self._session.execute(
                select(TariffPlanModel).where(TariffPlanModel.code == new_tariff_code)
            )
        ).scalar_one_or_none()
        if not new_plan:
            raise AppError("Неизвестный тариф")
        if current and new_plan.org_limit is not None and current.org_limit is not None:
            if new_plan.org_limit < current.org_limit:
                raise ForbiddenError("Понижение тарифа через API не поддерживается")
        sub.tariff_code = new_tariff_code
        sub.status = "active"
        sub.pending_tariff_code = None
        await self._session.commit()
        await self._emit_subscription_activated(
            user_id,
            {"tariff_code": new_tariff_code, "status": sub.status, "upgrade": True},
        )
        return {"tariff_code": sub.tariff_code, "status": sub.status}

    async def _apply_successful_payment(self, pay: PaymentModel) -> dict[str, Any]:
        pay.status = "succeeded"
        sub = await self._get_subscription(pay.user_id)
        if not sub:
            sub = SubscriptionModel(
                user_id=pay.user_id,
                tariff_code=pay.tariff_code,
                status="active",
                billing_period=pay.billing_period,
            )
            self._session.add(sub)
            now = datetime.now(UTC).replace(tzinfo=None)
            sub.period_start = now
            sub.period_end = self._period_end(now, pay.billing_period)
            return {"pending_tariff": None, "activated": True, "tariff_code": pay.tariff_code}

        if sub.status != "active":
            sub.pending_tariff_code = pay.tariff_code
            sub.billing_period = pay.billing_period
            sub.status = "pending_activation"
            return {"pending_tariff": pay.tariff_code, "activated": False}

        sub.tariff_code = pay.tariff_code
        sub.status = "active"
        sub.billing_period = pay.billing_period
        sub.pending_tariff_code = None
        now = datetime.now(UTC).replace(tzinfo=None)
        sub.period_start = now
        sub.period_end = self._period_end(now, pay.billing_period)
        return {"pending_tariff": None, "activated": True, "tariff_code": pay.tariff_code}

    async def _get_payment_for_update(self, external_id: str) -> PaymentModel | None:
        """Строка платежа под блокировкой — идемпотентность webhook/mock complete."""
        return (
            await self._session.execute(
                select(PaymentModel)
                .where(PaymentModel.external_id == external_id)
                .with_for_update()
            )
        ).scalar_one_or_none()

    async def _ensure_subscription(self, user_id: uuid.UUID) -> None:
        sub = await self._get_subscription(user_id)
        if not sub:
            self._session.add(
                SubscriptionModel(user_id=user_id, tariff_code="trial", status="trial")
            )

    async def _get_subscription(self, user_id: uuid.UUID) -> SubscriptionModel | None:
        return (
            await self._session.execute(
                select(SubscriptionModel).where(SubscriptionModel.user_id == user_id)
            )
        ).scalar_one_or_none()

    def _period_end(self, start: datetime, billing_period: str) -> datetime:
        if billing_period == "year":
            return start + timedelta(days=365)
        return start + timedelta(days=30)

    async def _emit_subscription_activated(self, user_id: uuid.UUID, extra: dict[str, Any]) -> None:
        payload = {"user_id": str(user_id), **extra}
        await self._publish(QUEUE_SUBSCRIPTION_ACTIVATED, payload)
