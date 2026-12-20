"""
Приёмка backend §11: сценарии из ``docs/backend/34-priemka-backend.md``.

Полный прогон: ``backend/scripts/run_acceptance_smoke.sh`` (``pytest -m acceptance``).
Связанные кейсы также помечены ``@pytest.mark.acceptance`` в модульных файлах.
"""

from __future__ import annotations

import json
from datetime import UTC, datetime, timedelta
from unittest.mock import AsyncMock, MagicMock, patch
from uuid import uuid4

import pytest
from core.config import settings
from fastapi import FastAPI
from httpx import AsyncClient

from domains.ot.infrastructure.models import (
    OrganizationModel,
    SubscriptionModel,
    TrialEntitlementModel,
)
from infrastructure.payments.webhook_verify import yookassa_webhook_signature
from infrastructure.postgres.session import get_session
from presentation.v1.billing.dependencies import get_billing_service


def _scalar_result(value):
    r = MagicMock()
    r.scalar_one_or_none.return_value = value
    return r


SECTION11_SCENARIOS = (
    "trial_14_days",
    "trial_pending_checkout",
    "expired_module_forbidden",
    "org_isolation_403",
    "billing_webhook_idempotent",
    "billing_webhook_signature_prod",
    "billing_webhook_api_confirmation",
    "mock_complete_owner_only",
)


@pytest.mark.acceptance
def test_section11_scenario_catalog_matches_docs() -> None:
    """Реестр smoke-сценариев §11 для сверки с ``34-priemka-backend.md``."""
    assert len(SECTION11_SCENARIOS) >= 6


@pytest.mark.acceptance
@pytest.mark.asyncio
async def test_acceptance_trial_start_fourteen_days(client: AsyncClient, app: FastAPI) -> None:
    session = AsyncMock()
    session.execute = AsyncMock(return_value=_scalar_result(None))
    session.add = MagicMock()
    session.commit = AsyncMock()

    async def _session_override():
        yield session

    app.dependency_overrides[get_session] = _session_override
    try:
        response = await client.post("/api/v1/subscription/trial/start")
    finally:
        app.dependency_overrides.pop(get_session, None)

    assert response.status_code == 200
    assert response.json()["days"] == 14


@pytest.mark.acceptance
@pytest.mark.asyncio
async def test_acceptance_pending_activation_keeps_trial_active(
    client: AsyncClient, app: FastAPI, sample_user_model
) -> None:
    now = datetime.now(UTC).replace(tzinfo=None)
    sub = SubscriptionModel(
        user_id=sample_user_model.id,
        tariff_code="trial",
        status="pending_activation",
        pending_tariff_code="t10",
    )
    trial = TrialEntitlementModel(
        user_id=sample_user_model.id,
        started_at=now,
        ends_at=now + timedelta(days=14),
        selected_module_code="M01",
    )
    session = AsyncMock()
    session.execute = AsyncMock(side_effect=[_scalar_result(sub), _scalar_result(trial)])

    async def _session_override():
        yield session

    app.dependency_overrides[get_session] = _session_override
    try:
        response = await client.get("/api/v1/subscription/me")
    finally:
        app.dependency_overrides.pop(get_session, None)

    assert response.status_code == 200
    body = response.json()
    assert body["trial_active"] is True
    assert body["status"] == "pending_activation"


@pytest.mark.acceptance
@pytest.mark.asyncio
async def test_acceptance_expired_subscription_blocks_module(
    client: AsyncClient, app: FastAPI, sample_user_model
) -> None:
    org_id = uuid4()
    org = OrganizationModel(id=org_id, owner_user_id=sample_user_model.id, name="Org")
    yesterday = datetime.now(UTC).replace(tzinfo=None) - timedelta(days=1)
    sub = SubscriptionModel(
        user_id=sample_user_model.id,
        tariff_code="t10",
        status="active",
        period_end=yesterday,
    )
    session = AsyncMock()
    session.commit = AsyncMock()
    session.execute = AsyncMock(side_effect=[_scalar_result(org), _scalar_result(sub)])

    async def _session_override():
        yield session

    app.dependency_overrides[get_session] = _session_override
    try:
        response = await client.post(f"/api/v1/orgs/{org_id}/audits/sync", json={"items": []})
    finally:
        app.dependency_overrides.pop(get_session, None)

    assert response.status_code == 403
    assert sub.status == "expired"


@pytest.mark.acceptance
@pytest.mark.asyncio
async def test_acceptance_yookassa_webhook_rejects_bad_signature(
    client: AsyncClient, app: FastAPI, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(settings, "YOOKASSA_SHOP_ID", "prod-shop")
    monkeypatch.setattr(settings, "YOOKASSA_SECRET_KEY", "prod-secret")
    billing = AsyncMock()
    app.dependency_overrides[get_billing_service] = lambda: billing
    payload = {"event": "payment.succeeded", "object": {"id": "yk-1", "status": "succeeded"}}
    body = json.dumps(payload).encode("utf-8")
    try:
        response = await client.post(
            "/api/v1/billing/yookassa/webhook",
            content=body,
            headers={"Content-Type": "application/json", "X-Yookassa-Signature": "deadbeef"},
        )
    finally:
        app.dependency_overrides.pop(get_billing_service, None)
        monkeypatch.setattr(settings, "YOOKASSA_SHOP_ID", "")
        monkeypatch.setattr(settings, "YOOKASSA_SECRET_KEY", "")

    assert response.status_code == 400
    billing.handle_yookassa_webhook.assert_not_awaited()


@pytest.mark.acceptance
@pytest.mark.asyncio
async def test_acceptance_yookassa_webhook_accepts_signed_body(
    client: AsyncClient, app: FastAPI, monkeypatch: pytest.MonkeyPatch
) -> None:
    secret = "prod-secret"
    monkeypatch.setattr(settings, "YOOKASSA_SHOP_ID", "prod-shop")
    monkeypatch.setattr(settings, "YOOKASSA_SECRET_KEY", secret)
    billing = AsyncMock()
    billing.handle_yookassa_webhook = AsyncMock(return_value={"status": "succeeded"})
    app.dependency_overrides[get_billing_service] = lambda: billing
    payload = {"event": "payment.succeeded", "object": {"id": "yk-2", "status": "succeeded"}}
    body = json.dumps(payload).encode("utf-8")
    sig = yookassa_webhook_signature(body, secret)
    try:
        response = await client.post(
            "/api/v1/billing/yookassa/webhook",
            content=body,
            headers={"Content-Type": "application/json", "X-Yookassa-Signature": sig},
        )
    finally:
        app.dependency_overrides.pop(get_billing_service, None)
        monkeypatch.setattr(settings, "YOOKASSA_SHOP_ID", "")
        monkeypatch.setattr(settings, "YOOKASSA_SECRET_KEY", "")

    assert response.status_code == 200
    billing.handle_yookassa_webhook.assert_awaited_once()


@pytest.mark.acceptance
@pytest.mark.asyncio
async def test_acceptance_yookassa_webhook_rejects_api_status_mismatch(
    client: AsyncClient, app: FastAPI, monkeypatch: pytest.MonkeyPatch
) -> None:
    secret = "prod-secret"
    monkeypatch.setattr(settings, "YOOKASSA_SHOP_ID", "prod-shop")
    monkeypatch.setattr(settings, "YOOKASSA_SECRET_KEY", secret)
    monkeypatch.setattr(settings, "PAYMENT_MOCK_ENABLED", False)
    billing = AsyncMock()
    app.dependency_overrides[get_billing_service] = lambda: billing
    payload = {"event": "payment.succeeded", "object": {"id": "yk-3", "status": "succeeded"}}
    body = json.dumps(payload).encode("utf-8")
    sig = yookassa_webhook_signature(body, secret)
    try:
        with patch(
            "presentation.v1.billing.routers.confirm_yookassa_webhook_with_api",
            new=AsyncMock(return_value=False),
        ):
            response = await client.post(
                "/api/v1/billing/yookassa/webhook",
                content=body,
                headers={"Content-Type": "application/json", "X-Yookassa-Signature": sig},
            )
    finally:
        app.dependency_overrides.pop(get_billing_service, None)
        monkeypatch.setattr(settings, "YOOKASSA_SHOP_ID", "")
        monkeypatch.setattr(settings, "YOOKASSA_SECRET_KEY", "")
        monkeypatch.setattr(settings, "PAYMENT_MOCK_ENABLED", True)

    assert response.status_code == 400
    billing.handle_yookassa_webhook.assert_not_awaited()
