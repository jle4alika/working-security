"""Клиент ЮKassa API v3 (httpx)."""

from __future__ import annotations

import uuid
from typing import Any

import httpx

from common.ports.payments import PaymentCreationResult
from core.logging import get_logger

logger = get_logger(__name__)

YOOKASSA_API = "https://api.yookassa.ru/v3"


class YooKassaClient:
    def __init__(
        self,
        shop_id: str,
        secret_key: str,
        *,
        client: httpx.AsyncClient | None = None,
    ) -> None:
        self._shop_id = shop_id
        self._secret_key = secret_key
        self._client = client
        self._owns_client = client is None

    async def __aenter__(self) -> YooKassaClient:
        if self._client is None:
            self._client = httpx.AsyncClient(
                base_url=YOOKASSA_API,
                auth=(self._shop_id, self._secret_key),
                timeout=30.0,
            )
        return self

    async def __aexit__(self, *args: object) -> None:
        if self._owns_client and self._client is not None:
            await self._client.aclose()
            self._client = None

    def _ephemeral_client(self) -> httpx.AsyncClient:
        return httpx.AsyncClient(
            base_url=YOOKASSA_API,
            auth=(self._shop_id, self._secret_key),
            timeout=30.0,
        )

    async def create_payment(
        self,
        *,
        amount_kopecks: int,
        description: str,
        metadata: dict[str, str],
        idempotence_key: str,
        return_url: str,
    ) -> PaymentCreationResult:
        value = f"{amount_kopecks / 100:.2f}"
        body: dict[str, Any] = {
            "amount": {"value": value, "currency": "RUB"},
            "confirmation": {"type": "redirect", "return_url": return_url},
            "capture": True,
            "description": description[:128],
            "metadata": metadata,
        }
        client = self._client or self._ephemeral_client()
        close_after = self._client is None
        try:
            resp = await client.post(
                "/payments",
                json=body,
                headers={"Idempotence-Key": idempotence_key or str(uuid.uuid4())},
            )
        finally:
            if close_after:
                await client.aclose()
        if resp.status_code >= 400:
            logger.error("ЮKassa create_payment %s: %s", resp.status_code, resp.text)
            resp.raise_for_status()
        data = resp.json()
        confirmation = data.get("confirmation") or {}
        return PaymentCreationResult(
            external_id=data["id"],
            confirmation_url=confirmation.get("confirmation_url", return_url),
            status=data.get("status", "pending"),
        )

    async def get_payment(self, external_id: str) -> dict[str, Any]:
        client = self._client or self._ephemeral_client()
        close_after = self._client is None
        try:
            resp = await client.get(f"/payments/{external_id}")
        finally:
            if close_after:
                await client.aclose()
        resp.raise_for_status()
        data = resp.json()
        if not isinstance(data, dict):
            return {}
        return data

    async def get_payment_status(self, external_id: str) -> str:
        return self._payment_status_from_body(await self.get_payment(external_id))

    @staticmethod
    def _payment_status_from_body(data: dict[str, Any]) -> str:
        return str(data.get("status") or "unknown")
