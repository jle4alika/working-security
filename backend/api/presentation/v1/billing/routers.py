from __future__ import annotations

import json

from fastapi import APIRouter, Depends, Request
from pydantic import BaseModel

from common.exceptions.errors import AppError
from core.config import settings
from application.billing.ports import AbstractBillingService, AbstractSubscriptionService
from domains.users.infrastructure.models import UserModel
from domains.users.infrastructure.auth import current_active_user
from infrastructure.payments.webhook_ip_allowlist import yookassa_webhook_ip_allowed
from infrastructure.payments.webhook_payment_confirm import confirm_yookassa_webhook_with_api
from infrastructure.payments.webhook_verify import verify_yookassa_webhook
from presentation.v1.billing.dependencies import get_billing_service, get_subscription_service

router = APIRouter(tags=["billing"])


class TrialModuleBody(BaseModel):
    module_code: str


class CheckoutBody(BaseModel):
    tariff_code: str
    billing_period: str = "month"
    offer_accepted: bool = True


class UpgradeBody(BaseModel):
    tariff_code: str


@router.get("/subscription/me")
async def subscription_me(
    user: UserModel = Depends(current_active_user),
    subscription: AbstractSubscriptionService = Depends(get_subscription_service),
):
    return await subscription.subscription_view(user.id)


@router.post("/subscription/trial/start")
async def trial_start(
    user: UserModel = Depends(current_active_user),
    subscription: AbstractSubscriptionService = Depends(get_subscription_service),
):
    return await subscription.start_trial(user.id)


@router.post("/subscription/trial/select-module")
async def trial_select_module(
    body: TrialModuleBody,
    user: UserModel = Depends(current_active_user),
    subscription: AbstractSubscriptionService = Depends(get_subscription_service),
):
    return await subscription.select_trial_module(user.id, body.module_code)


@router.post("/subscription/checkout")
async def checkout(
    body: CheckoutBody,
    user: UserModel = Depends(current_active_user),
    billing: AbstractBillingService = Depends(get_billing_service),
):
    if not body.offer_accepted:
        raise AppError("Необходимо принять оферту")
    try:
        result = await billing.create_payment(
            user.id,
            tariff_code=body.tariff_code,
            billing_period=body.billing_period,
        )
    except ValueError as exc:
        raise AppError("Реальная оплата не настроена") from exc
    if settings.PAYMENT_MOCK_ENABLED:
        result["mock_complete_url"] = result["payment_url"]
    return result


@router.post("/subscription/activate-pending")
async def activate_pending(
    user: UserModel = Depends(current_active_user),
    billing: AbstractBillingService = Depends(get_billing_service),
):
    return await billing.activate_pending(user.id)


@router.post("/subscription/upgrade")
async def upgrade_subscription(
    body: UpgradeBody,
    user: UserModel = Depends(current_active_user),
    billing: AbstractBillingService = Depends(get_billing_service),
):
    return await billing.upgrade_tariff(user.id, body.tariff_code)


@router.post("/billing/yookassa/webhook")
async def yookassa_webhook(
    request: Request,
    billing: AbstractBillingService = Depends(get_billing_service),
):
    body = await request.body()
    if not yookassa_webhook_ip_allowed(request):
        raise AppError("Недействительное уведомление")
    if not verify_yookassa_webhook(body, dict(request.headers)):
        raise AppError("Недействительное уведомление")
    payload = json.loads(body.decode("utf-8"))
    shop_id = (settings.YOOKASSA_SHOP_ID or "").strip()
    secret = (settings.YOOKASSA_SECRET_KEY or "").strip()
    if shop_id and secret and not settings.PAYMENT_MOCK_ENABLED:
        obj = payload.get("object") if isinstance(payload.get("object"), dict) else payload
        if isinstance(obj, dict) and not await confirm_yookassa_webhook_with_api(
            obj, shop_id=shop_id, secret_key=secret
        ):
            raise AppError("Платёж не подтверждён в ЮKassa")
    return await billing.handle_yookassa_webhook(payload)


@router.post("/billing/mock/complete/{payment_id}")
async def mock_complete_payment(
    payment_id: str,
    user: UserModel = Depends(current_active_user),
    billing: AbstractBillingService = Depends(get_billing_service),
):
    if not settings.PAYMENT_MOCK_ENABLED:
        raise AppError("Имитатор отключён")
    return await billing.complete_mock_payment(payment_id, user_id=user.id)
