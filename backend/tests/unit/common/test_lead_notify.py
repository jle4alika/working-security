from __future__ import annotations

from unittest.mock import AsyncMock

import pytest

from core.config import settings
from infrastructure.smtp.lead_notify import notify_operator_about_lead, operator_notify_email


def test_operator_notify_email_falls_back_to_from(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(settings.smtp, "OPERATOR_EMAIL", "")
    monkeypatch.setattr(settings.smtp, "FROM_EMAIL", "noreply@example.com")
    assert operator_notify_email() == "noreply@example.com"


@pytest.mark.asyncio
async def test_notify_uses_smtp_port(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(settings.smtp, "OPERATOR_EMAIL", "ops@example.com")
    smtp = AsyncMock()
    smtp.send = AsyncMock()
    await notify_operator_about_lead(
        smtp,
        kind="connection",
        lead_id="abc",
        contact_email="lead@example.com",
    )
    smtp.send.assert_awaited_once()
    assert smtp.send.await_args.kwargs["to"] == "ops@example.com"
