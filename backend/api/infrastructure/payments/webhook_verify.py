"""Проверка входящих webhook ЮKassa."""

from __future__ import annotations

import hashlib
import hmac

from core.config import settings
from core.logging import get_logger

logger = get_logger(__name__)

# Официальный список IP ЮKassa — для prod allowlist на nginx/ingress (см. docs).
_SIGNATURE_HEADERS = ("x-yookassa-signature", "x-content-hmac")


def yookassa_webhook_signature(body: bytes, secret: str) -> str:
    """HMAC-SHA256 (hex) тела уведомления — заголовок ``X-Yookassa-Signature``."""
    return hmac.new(secret.encode("utf-8"), body, hashlib.sha256).hexdigest()


def _normalize_headers(headers: dict[str, str]) -> dict[str, str]:
    return {name.lower(): value for name, value in headers.items()}


def verify_yookassa_webhook(body: bytes, headers: dict[str, str]) -> bool:
    """
    Подлинность webhook.

    Если ``YOOKASSA_SHOP_ID`` не задан (mock/dev), достаточно непустого тела.
    При настроенном магазине требуется HMAC-SHA256 в ``X-Yookassa-Signature``
    или ``X-Content-HMAC`` (значение hex или ``sha256=<hex>``).
    """
    if not body:
        logger.warning("ЮKassa webhook: пустое тело")
        return False

    shop_id = (settings.YOOKASSA_SHOP_ID or "").strip()
    if not shop_id:
        return True

    secret = (settings.YOOKASSA_SECRET_KEY or "").strip()
    if not secret:
        logger.warning("ЮKassa webhook: YOOKASSA_SHOP_ID без YOOKASSA_SECRET_KEY")
        return False

    expected = yookassa_webhook_signature(body, secret)
    hdrs = _normalize_headers(headers)
    for header_name in _SIGNATURE_HEADERS:
        received = hdrs.get(header_name)
        if not received:
            continue
        candidate = received.strip()
        if candidate.lower().startswith("sha256="):
            candidate = candidate.split("=", 1)[1].strip()
        if hmac.compare_digest(candidate.lower(), expected.lower()):
            return True

    logger.warning("ЮKassa webhook: недействительная подпись")
    return False
