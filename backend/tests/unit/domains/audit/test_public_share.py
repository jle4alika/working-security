"""Публичный отчёт М01: TTL и состав ответа."""

from __future__ import annotations

from datetime import datetime, timedelta
from uuid import uuid4

import pytest

from domains.ot.infrastructure.persistence.audit_public_share import (
    new_share_expires_at,
    share_token_is_active,
    utc_now_naive,
)
from domains.ot.infrastructure.models import PublicShareTokenModel


def test_new_share_expires_at_uses_settings(monkeypatch) -> None:
    from core import config as config_mod

    monkeypatch.setattr(config_mod.settings, "PUBLIC_AUDIT_SHARE_TTL_DAYS", 7)
    before = utc_now_naive()
    expires = new_share_expires_at()
    assert expires >= before + timedelta(days=7) - timedelta(seconds=2)
    assert expires <= before + timedelta(days=7) + timedelta(seconds=2)


def test_expired_share_token_inactive() -> None:
    tok = PublicShareTokenModel(
        token="t",
        resource_type="audit",
        resource_id=uuid4(),
        expires_at=utc_now_naive() - timedelta(hours=1),
    )
    assert not share_token_is_active(tok)
