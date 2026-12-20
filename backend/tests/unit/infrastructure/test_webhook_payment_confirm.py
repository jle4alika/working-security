"""Сверка webhook ЮKassa с API."""

from __future__ import annotations

from unittest.mock import AsyncMock, patch

import pytest

from infrastructure.payments.webhook_payment_confirm import confirm_yookassa_webhook_with_api


@pytest.mark.asyncio
async def test_confirm_matches_status() -> None:
    with patch(
        "infrastructure.payments.webhook_payment_confirm.YooKassaClient.get_payment",
        new=AsyncMock(return_value={"id": "pay-1", "status": "succeeded"}),
    ):
        ok = await confirm_yookassa_webhook_with_api(
            {"id": "pay-1", "status": "succeeded"},
            shop_id="1",
            secret_key="secret",
        )
    assert ok is True


@pytest.mark.asyncio
async def test_confirm_rejects_status_mismatch() -> None:
    with patch(
        "infrastructure.payments.webhook_payment_confirm.YooKassaClient.get_payment",
        new=AsyncMock(return_value={"id": "pay-1", "status": "pending"}),
    ):
        ok = await confirm_yookassa_webhook_with_api(
            {"id": "pay-1", "status": "succeeded"},
            shop_id="1",
            secret_key="secret",
        )
    assert ok is False
