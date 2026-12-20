from __future__ import annotations

from fastapi import Depends, Request
from sqlalchemy.ext.asyncio import AsyncSession

from core.config import settings
from application.billing.ports import AbstractBillingService, AbstractSubscriptionService
from domains.ot.infrastructure.persistence.billing_application import BillingApplication
from domains.ot.infrastructure.persistence.subscription_service import SubscriptionService
from infrastructure.payments.factory import build_payment_gateway
from infrastructure.postgres.session import get_session


def get_billing_service(
    request: Request,
    session: AsyncSession = Depends(get_session),
) -> AbstractBillingService:
    base = str(request.base_url).rstrip("/")
    gateway = build_payment_gateway(settings, api_base_url=base)
    return BillingApplication(
        session,
        gateway,
        return_url=settings.PAYMENT_RETURN_URL,
    )


def get_subscription_service(
    session: AsyncSession = Depends(get_session),
) -> AbstractSubscriptionService:
    return SubscriptionService(session)
