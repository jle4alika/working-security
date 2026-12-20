"""Сверка тела webhook ЮKassa с GET /v3/payments/{id} (усиление AG-02)."""

from __future__ import annotations

from typing import Any

from core.logging import get_logger
from infrastructure.payments.yookassa_client import YooKassaClient

logger = get_logger(__name__)


async def confirm_yookassa_webhook_with_api(
    webhook_object: dict[str, Any],
    *,
    shop_id: str,
    secret_key: str,
) -> bool:
    """
    Сравнивает ``status`` в уведомлении со статусом в API ЮKassa.

    При ошибке сети или расхождении возвращает ``False``.
    """
    external_id = webhook_object.get("id")
    if not external_id:
        logger.warning("ЮKassa webhook: нет id платежа для сверки с API")
        return False
    webhook_status = str(webhook_object.get("status") or "").strip()
    try:
        async with YooKassaClient(shop_id, secret_key) as client:
            remote = await client.get_payment(str(external_id))
    except Exception:
        logger.warning("ЮKassa webhook: не удалось получить платёж %s", external_id, exc_info=True)
        return False
    api_status = YooKassaClient._payment_status_from_body(remote)
    if webhook_status and webhook_status != api_status:
        logger.warning(
            "ЮKassa webhook: статус %s не совпал с API %s для %s",
            webhook_status,
            api_status,
            external_id,
        )
        return False
    return True
