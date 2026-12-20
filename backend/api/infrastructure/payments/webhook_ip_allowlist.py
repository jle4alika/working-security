"""Проверка IP источника webhook ЮKassa (опционально, см. integraciya-yookassa.md)."""

from __future__ import annotations

import ipaddress
from functools import lru_cache

from fastapi import Request

from core.config import settings
from core.logging import get_logger

logger = get_logger(__name__)

# Официальные диапазоны уведомлений ЮKassa (документация провайдера).
_YOOKASSA_WEBHOOK_NETWORKS: tuple[str, ...] = (
    "185.71.76.0/27",
    "185.71.77.0/27",
    "77.75.153.0/25",
    "77.75.156.11/32",
    "77.75.156.35/32",
    "77.75.154.128/25",
    "2a02:5180::/32",
)


@lru_cache(maxsize=1)
def _yookassa_networks() -> tuple[ipaddress.IPv4Network | ipaddress.IPv6Network, ...]:
    return tuple(ipaddress.ip_network(cidr) for cidr in _YOOKASSA_WEBHOOK_NETWORKS)


def _client_ip(request: Request) -> str:
    if settings.TRUST_PROXY_HEADERS:
        forwarded = request.headers.get("x-forwarded-for")
        if forwarded:
            return forwarded.split(",")[0].strip()
    if request.client:
        return request.client.host
    return ""


def is_yookassa_webhook_ip(request: Request) -> bool:
    raw = _client_ip(request)
    if not raw:
        return False
    try:
        addr = ipaddress.ip_address(raw)
    except ValueError:
        return False
    return any(addr in net for net in _yookassa_networks())


def yookassa_webhook_ip_allowed(request: Request) -> bool:
    """
    Разрешён ли источник webhook.

    Выключено по умолчанию (``YOOKASSA_WEBHOOK_IP_ALLOWLIST_ENABLED``).
    В mock/dev без проверки, даже если флаг включён ошибочно.
    """
    if not settings.YOOKASSA_WEBHOOK_IP_ALLOWLIST_ENABLED:
        return True
    shop_id = (settings.YOOKASSA_SHOP_ID or "").strip()
    if not shop_id or settings.PAYMENT_MOCK_ENABLED:
        return True
    allowed = is_yookassa_webhook_ip(request)
    if not allowed:
        logger.warning("ЮKassa webhook: IP %s не в allowlist", _client_ip(request))
    return allowed
