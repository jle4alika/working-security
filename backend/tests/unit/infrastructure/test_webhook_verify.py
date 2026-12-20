"""ЮKassa: проверка подписи webhook."""

from __future__ import annotations

import json

import pytest

from core.config import settings
from infrastructure.payments.webhook_verify import (
    verify_yookassa_webhook,
    yookassa_webhook_signature,
)


def test_verify_allows_nonempty_body_without_shop_id(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(settings, "YOOKASSA_SHOP_ID", "")
    monkeypatch.setattr(settings, "YOOKASSA_SECRET_KEY", "")
    assert verify_yookassa_webhook(b'{"event":"payment.succeeded"}', {}) is True


def test_verify_rejects_empty_body() -> None:
    assert verify_yookassa_webhook(b"", {}) is False


def test_verify_requires_signature_when_shop_configured(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(settings, "YOOKASSA_SHOP_ID", "123456")
    monkeypatch.setattr(settings, "YOOKASSA_SECRET_KEY", "live_secret")
    body = json.dumps({"event": "payment.succeeded"}).encode("utf-8")
    assert verify_yookassa_webhook(body, {}) is False


def test_verify_accepts_valid_hmac_header(monkeypatch: pytest.MonkeyPatch) -> None:
    secret = "live_secret"
    monkeypatch.setattr(settings, "YOOKASSA_SHOP_ID", "123456")
    monkeypatch.setattr(settings, "YOOKASSA_SECRET_KEY", secret)
    body = json.dumps({"event": "payment.succeeded"}).encode("utf-8")
    sig = yookassa_webhook_signature(body, secret)
    assert verify_yookassa_webhook(body, {"X-Yookassa-Signature": sig}) is True
    assert verify_yookassa_webhook(body, {"X-Content-HMAC": f"sha256={sig}"}) is True
