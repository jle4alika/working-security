"""API: gates подписки, subscription/me, пробный выбор модуля."""

from __future__ import annotations

from datetime import UTC, datetime, timedelta
from unittest.mock import AsyncMock, MagicMock
from uuid import uuid4

import pytest
from fastapi import FastAPI
from httpx import AsyncClient

from domains.ot.infrastructure.models import (
    OrganizationModel,
    SubscriptionModel,
    TariffPlanModel,
    TrialEntitlementModel,
)
from infrastructure.postgres.session import get_session


def _scalar_result(value):
    r = MagicMock()
    r.scalar_one_or_none.return_value = value
    return r


@pytest.mark.asyncio
async def test_subscription_me_pending_activation_trial_active(
    client: AsyncClient, app: FastAPI, sample_user_model
) -> None:
    now = datetime.now(UTC).replace(tzinfo=None)
    sub = SubscriptionModel(
        user_id=sample_user_model.id,
        tariff_code="trial",
        status="pending_activation",
        pending_tariff_code="t10",
        billing_period="month",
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
    assert body["status"] == "pending_activation"
    assert body["pending_tariff_code"] == "t10"
    assert body["trial_active"] is True
    assert body["trial_selected_module"] == "M01"


@pytest.mark.asyncio
async def test_trial_select_module_rejects_extended(
    client: AsyncClient, app: FastAPI, sample_user_model
) -> None:
    now = datetime.now(UTC).replace(tzinfo=None)
    trial = TrialEntitlementModel(
        user_id=sample_user_model.id,
        started_at=now,
        ends_at=now + timedelta(days=14),
    )
    session = AsyncMock()
    session.execute = AsyncMock(return_value=_scalar_result(trial))
    session.commit = AsyncMock()

    async def _session_override():
        yield session

    app.dependency_overrides[get_session] = _session_override
    try:
        response = await client.post(
            "/api/v1/subscription/trial/select-module",
            json={"module_code": "M18"},
        )
    finally:
        app.dependency_overrides.pop(get_session, None)

    assert response.status_code == 400
    assert "Расширенные" in response.json()["detail"]


@pytest.mark.asyncio
async def test_m18_list_403_on_junior_tariff(
    client: AsyncClient, app: FastAPI, sample_user_model
) -> None:
    org_id = uuid4()
    org = OrganizationModel(id=org_id, owner_user_id=sample_user_model.id, name="Org")
    sub = SubscriptionModel(user_id=sample_user_model.id, tariff_code="t5", status="active")
    plan = TariffPlanModel(code="t5", includes_extended_modules=False, org_limit=5)
    session = AsyncMock()
    session.execute = AsyncMock(
        side_effect=[_scalar_result(org), _scalar_result(sub), _scalar_result(plan)]
    )

    async def _session_override():
        yield session

    app.dependency_overrides[get_session] = _session_override
    try:
        response = await client.get(f"/api/v1/orgs/{org_id}/plant3d")
    finally:
        app.dependency_overrides.pop(get_session, None)

    assert response.status_code == 403


@pytest.mark.asyncio
async def test_m05_list_ok_during_pending_activation_trial(
    client: AsyncClient, app: FastAPI, sample_user_model
) -> None:
    org_id = uuid4()
    org = OrganizationModel(id=org_id, owner_user_id=sample_user_model.id, name="Org")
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
    list_rows = MagicMock()
    list_rows.scalars.return_value = []
    session.execute = AsyncMock(
        side_effect=[
            _scalar_result(org),
            _scalar_result(sub),
            _scalar_result(trial),
            list_rows,
        ]
    )

    async def _session_override():
        yield session

    app.dependency_overrides[get_session] = _session_override
    try:
        response = await client.get(f"/api/v1/orgs/{org_id}/training")
    finally:
        app.dependency_overrides.pop(get_session, None)

    assert response.status_code == 200
