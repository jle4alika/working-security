"""Контракты платёжного шлюза (общий для application и infrastructure)."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Protocol


@dataclass(frozen=True)
class PaymentCreationResult:
    external_id: str
    confirmation_url: str
    status: str = "pending"


class AbstractPaymentGateway(Protocol):
    async def create_payment(
        self,
        *,
        amount_kopecks: int,
        description: str,
        metadata: dict[str, str],
        idempotence_key: str,
        return_url: str,
    ) -> PaymentCreationResult: ...

    async def get_payment_status(self, external_id: str) -> str: ...
