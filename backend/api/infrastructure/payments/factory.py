"""Фабрика платёжного шлюза по настройкам."""

from __future__ import annotations

from common.ports.payments import AbstractPaymentGateway
from infrastructure.payments.mock_gateway import MockPaymentGateway
from infrastructure.payments.yookassa_client import YooKassaClient
from core.config import Settings


def build_payment_gateway(
    settings: Settings, *, api_base_url: str = "http://test"
) -> AbstractPaymentGateway:
    if settings.PAYMENT_MOCK_ENABLED:
        return MockPaymentGateway(api_base_url=api_base_url)
    if not settings.YOOKASSA_SHOP_ID or not settings.YOOKASSA_SECRET_KEY:
        raise ValueError(
            "ЮKassa: задайте YOOKASSA_SHOP_ID и YOOKASSA_SECRET_KEY или включите PAYMENT_MOCK_ENABLED"
        )
    return YooKassaClient(settings.YOOKASSA_SHOP_ID, settings.YOOKASSA_SECRET_KEY)
