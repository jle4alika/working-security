"""Публичные заявки: письмо оператору через SMTP-порт."""

from __future__ import annotations

from unittest.mock import AsyncMock, MagicMock

import pytest
from fastapi import FastAPI
from httpx import AsyncClient

from core.config import settings
from infrastructure.postgres.session import get_session
from infrastructure.smtp.repository import get_smtp_repository


@pytest.mark.asyncio
async def test_connection_lead_notifies_operator(
    client: AsyncClient, app: FastAPI, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(settings.smtp, "OPERATOR_EMAIL", "ops@example.com")
    session = AsyncMock()
    session.add = MagicMock()
    session.commit = AsyncMock()
    smtp = AsyncMock()
    smtp.send = AsyncMock()

    async def _session_override():
        yield session

    app.dependency_overrides[get_session] = _session_override
    app.dependency_overrides[get_smtp_repository] = lambda: smtp
    try:
        response = await client.post(
            "/api/v1/public/leads/connection",
            json={
                "contact_email": "lead@example.com",
                "policy_ack": True,
                "organization_name": "Цех",
            },
        )
    finally:
        app.dependency_overrides.pop(get_session, None)
        app.dependency_overrides.pop(get_smtp_repository, None)

    assert response.status_code == 201
    smtp.send.assert_awaited_once()
    kwargs = smtp.send.await_args.kwargs
    assert kwargs["to"] == "ops@example.com"
    assert "connection" in kwargs["subject"]
    assert "lead@example.com" in kwargs["body"]


@pytest.mark.asyncio
async def test_special_tariff_lead_notifies_operator(
    client: AsyncClient, app: FastAPI, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(settings.smtp, "OPERATOR_EMAIL", "ops@example.com")
    session = AsyncMock()
    session.add = MagicMock()
    session.commit = AsyncMock()
    smtp = AsyncMock()
    smtp.send = AsyncMock()

    async def _session_override():
        yield session

    app.dependency_overrides[get_session] = _session_override
    app.dependency_overrides[get_smtp_repository] = lambda: smtp
    try:
        response = await client.post(
            "/api/v1/public/leads/special-tariff",
            json={
                "contact_email": "spec@example.com",
                "policy_ack": True,
                "basis_type": "club",
            },
        )
    finally:
        app.dependency_overrides.pop(get_session, None)
        app.dependency_overrides.pop(get_smtp_repository, None)

    assert response.status_code == 201
    smtp.send.assert_awaited_once()
    kwargs = smtp.send.await_args.kwargs
    assert kwargs["to"] == "ops@example.com"
    assert "special-tariff" in kwargs["subject"]


@pytest.mark.asyncio
async def test_lead_notify_smtp_failure_does_not_break_create(
    client: AsyncClient, app: FastAPI
) -> None:
    session = AsyncMock()
    session.add = MagicMock()
    session.commit = AsyncMock()
    smtp = AsyncMock()
    smtp.send = AsyncMock(side_effect=RuntimeError("smtp down"))

    async def _session_override():
        yield session

    app.dependency_overrides[get_session] = _session_override
    app.dependency_overrides[get_smtp_repository] = lambda: smtp
    try:
        response = await client.post(
            "/api/v1/public/leads/connection",
            json={"contact_email": "lead@example.com", "policy_ack": True},
        )
    finally:
        app.dependency_overrides.pop(get_session, None)
        app.dependency_overrides.pop(get_smtp_repository, None)

    assert response.status_code == 201
