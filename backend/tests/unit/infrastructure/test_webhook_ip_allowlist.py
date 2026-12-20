"""ЮKassa: опциональный IP allowlist webhook."""

from __future__ import annotations

from unittest.mock import MagicMock

from core.config import settings
from infrastructure.payments.webhook_ip_allowlist import (
    is_yookassa_webhook_ip,
    yookassa_webhook_ip_allowed,
)


def test_allowlist_disabled_by_default(monkeypatch) -> None:
    monkeypatch.setattr(settings, "YOOKASSA_WEBHOOK_IP_ALLOWLIST_ENABLED", False)
    request = MagicMock()
    request.headers = {}
    request.client.host = "203.0.113.1"
    assert yookassa_webhook_ip_allowed(request) is True


def test_allowlist_skipped_in_mock(monkeypatch) -> None:
    monkeypatch.setattr(settings, "YOOKASSA_WEBHOOK_IP_ALLOWLIST_ENABLED", True)
    monkeypatch.setattr(settings, "PAYMENT_MOCK_ENABLED", True)
    monkeypatch.setattr(settings, "YOOKASSA_SHOP_ID", "shop")
    request = MagicMock()
    request.headers = {}
    request.client.host = "203.0.113.1"
    assert yookassa_webhook_ip_allowed(request) is True


def test_yookassa_ip_in_official_range(monkeypatch) -> None:
    monkeypatch.setattr(settings, "TRUST_PROXY_HEADERS", False)
    request = MagicMock()
    request.headers = {}
    request.client.host = "185.71.76.10"
    assert is_yookassa_webhook_ip(request) is True


def test_allowlist_rejects_unknown_ip(monkeypatch) -> None:
    monkeypatch.setattr(settings, "YOOKASSA_WEBHOOK_IP_ALLOWLIST_ENABLED", True)
    monkeypatch.setattr(settings, "PAYMENT_MOCK_ENABLED", False)
    monkeypatch.setattr(settings, "YOOKASSA_SHOP_ID", "shop")
    monkeypatch.setattr(settings, "TRUST_PROXY_HEADERS", False)
    request = MagicMock()
    request.headers = {}
    request.client.host = "203.0.113.50"
    assert yookassa_webhook_ip_allowed(request) is False
