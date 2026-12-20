"""Имитатор платёжного шлюза (dev, PAYMENT_MOCK_ENABLED)."""

from __future__ import annotations

import uuid

from common.ports.payments import PaymentCreationResult


class MockPaymentGateway:
    def __init__(self, api_base_url: str = "http://test") -> None:
        self._api_base = api_base_url.rstrip("/")

    async def create_payment(
        self,
        *,
        amount_kopecks: int,
        description: str,
        metadata: dict[str, str],
        idempotence_key: str,
        return_url: str,
    ) -> PaymentCreationResult:
        payment_id = str(uuid.uuid4())
        url = f"{self._api_base}/api/v1/billing/mock/complete/{payment_id}"
        return PaymentCreationResult(external_id=payment_id, confirmation_url=url, status="pending")

    async def get_payment_status(self, external_id: str) -> str:
        return "pending"
