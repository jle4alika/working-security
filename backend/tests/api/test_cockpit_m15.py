"""API: пульт М15 — сводка, задачи, гонка snapshot."""

from __future__ import annotations

from unittest.mock import AsyncMock, MagicMock, patch
from uuid import uuid4

import pytest
from fastapi import FastAPI
from httpx import AsyncClient
from sqlalchemy.exc import IntegrityError

from common.exceptions.errors import ForbiddenError
from domains.ot.infrastructure.persistence.module_access import ModuleAccessService
from presentation.v1.dependencies import org_access

from domains.ot.infrastructure.models import (
    CockpitSnapshotModel,
    ModuleDefinitionModel,
    OrganizationModel,
    SubscriptionModel,
    TariffModuleAccessModel,
    TariffPlanModel,
)
from infrastructure.postgres.session import get_session


def _scalar_result(value):
    r = MagicMock()
    r.scalar_one_or_none.return_value = value
    r.scalar_one.return_value = value
    return r


def _list_result(items):
    r = MagicMock()
    r.scalars.return_value.all.return_value = items
    return r


@pytest.mark.asyncio
async def test_cockpit_summary_returns_directions_and_tasks(
    client: AsyncClient, app: FastAPI, sample_user_model, monkeypatch
) -> None:
    monkeypatch.setattr(
        "domains.ot.infrastructure.persistence.cockpit_read_model._collect_overdue_tasks",
        AsyncMock(return_value=[]),
    )
    org = OrganizationModel(id=uuid4(), owner_user_id=sample_user_model.id, name="Завод")
    sub = SubscriptionModel(user_id=sample_user_model.id, tariff_code="t10", status="active")
    plan = TariffPlanModel(code="t10", includes_extended_modules=False, org_limit=10)
    plan.id = uuid4()
    mod = ModuleDefinitionModel(code="M15")
    mod.id = uuid4()
    access = TariffModuleAccessModel(tariff_plan_id=plan.id, module_id=mod.id, enabled=True)
    session = AsyncMock()
    session.commit = AsyncMock()
    session.flush = AsyncMock()
    session.add = MagicMock()
    session.rollback = AsyncMock()
    session.execute = AsyncMock(
        side_effect=[
            _scalar_result(sub),
            _scalar_result(mod),
            _scalar_result(plan),
            _scalar_result(access),
            _list_result([org]),
            _scalar_result(None),
        ]
    )

    async def _session_override():
        yield session

    app.dependency_overrides[get_session] = _session_override
    try:
        response = await client.get("/api/v1/cockpit/summary")
    finally:
        app.dependency_overrides.pop(get_session, None)

    assert response.status_code == 200
    body = response.json()
    assert body["directions"]
    assert isinstance(body["tasks"], list)
    assert body["weights_note"]


@pytest.mark.asyncio
async def test_cockpit_parallel_snapshot_create_does_not_500(
    client: AsyncClient, app: FastAPI, sample_user_model
) -> None:
    sub = SubscriptionModel(user_id=sample_user_model.id, tariff_code="t10", status="active")
    plan = TariffPlanModel(code="t10", includes_extended_modules=False, org_limit=10)
    plan.id = uuid4()
    mod = ModuleDefinitionModel(code="M15")
    mod.id = uuid4()
    access = TariffModuleAccessModel(tariff_plan_id=plan.id, module_id=mod.id, enabled=True)
    existing = CockpitSnapshotModel(
        user_id=sample_user_model.id, global_index=5, directions={"training": {"value": 50}}
    )
    session = AsyncMock()
    session.commit = AsyncMock()

    async def _flush():
        raise IntegrityError("insert", {}, Exception("uq"))

    session.flush = AsyncMock(side_effect=_flush)
    session.rollback = AsyncMock()
    session.add = MagicMock()
    session.execute = AsyncMock(
        side_effect=[
            _scalar_result(sub),
            _scalar_result(mod),
            _scalar_result(plan),
            _scalar_result(access),
            _list_result([]),
            _scalar_result(None),
            _scalar_result(existing),
        ]
    )

    async def _session_override():
        yield session

    app.dependency_overrides[get_session] = _session_override
    try:
        response = await client.get("/api/v1/cockpit/summary")
    finally:
        app.dependency_overrides.pop(get_session, None)

    assert response.status_code == 200
    assert response.json()["global_index"] == 5
    session.rollback.assert_awaited()


@pytest.mark.asyncio
async def test_cockpit_m15_gate_returns_403(client: AsyncClient, app: FastAPI) -> None:
    with patch.object(
        ModuleAccessService,
        "ensure_module",
        new=AsyncMock(side_effect=ForbiddenError("Модуль недоступен")),
    ):
        response = await client.get("/api/v1/cockpit/feed")
    assert response.status_code == 403


@pytest.mark.asyncio
async def test_cockpit_radar_foreign_org_returns_403(
    client: AsyncClient, app: FastAPI, sample_user_model
) -> None:
    foreign_org = uuid4()

    async def _deny_org_access(org_id, user=None, session=None):
        raise ForbiddenError("Организация не найдена или недоступна")

    with patch.object(ModuleAccessService, "ensure_module", new=AsyncMock(return_value=None)):
        app.dependency_overrides[org_access.require_org_access] = _deny_org_access
        try:
            response = await client.get(f"/api/v1/cockpit/orgs/{foreign_org}/radar")
        finally:
            app.dependency_overrides.pop(org_access.require_org_access, None)
    assert response.status_code == 403


@pytest.mark.asyncio
async def test_cockpit_radar_response_shape(
    client: AsyncClient, app: FastAPI, sample_user_model
) -> None:
    org_id = uuid4()
    org = OrganizationModel(id=org_id, owner_user_id=sample_user_model.id, name="Завод")
    session = AsyncMock()
    session.commit = AsyncMock()
    session.execute = AsyncMock(
        side_effect=[
            _scalar_result(org),
            _list_result([]),
            _list_result([]),
            _list_result([]),
        ]
    )

    async def _session_override():
        yield session

    app.dependency_overrides[get_session] = _session_override
    with patch.object(ModuleAccessService, "ensure_module", new=AsyncMock(return_value=None)):
        try:
            response = await client.get(f"/api/v1/cockpit/orgs/{org_id}/radar")
        finally:
            app.dependency_overrides.pop(get_session, None)
    assert response.status_code == 200
    body = response.json()
    assert body["organization_id"] == str(org_id)
    assert set(body["directions"]) == {"training", "medical", "prescriptions", "audit"}
    assert body["directions"]["medical"]["status"] == "no_data"
    assert body["expense_forecast"]["status"] == "no_data"
    assert "problems" in body


@pytest.mark.asyncio
async def test_cockpit_feed_response_shape(
    client: AsyncClient, app: FastAPI, sample_user_model
) -> None:
    session = AsyncMock()
    session.commit = AsyncMock()
    session.execute = AsyncMock(side_effect=[_list_result([])])

    async def _session_override():
        yield session

    app.dependency_overrides[get_session] = _session_override
    with patch.object(ModuleAccessService, "ensure_module", new=AsyncMock(return_value=None)):
        try:
            response = await client.get("/api/v1/cockpit/feed")
        finally:
            app.dependency_overrides.pop(get_session, None)
    assert response.status_code == 200
    body = response.json()
    assert body["days"] == 90
    assert body["events"] == []
    assert body["empty_reason"] == "no_organizations"


@pytest.mark.asyncio
async def test_cockpit_share_foreign_org_returns_403(client: AsyncClient, app: FastAPI) -> None:
    foreign_org = uuid4()

    async def _deny_org_access(org_id, user=None, session=None):
        raise ForbiddenError("Организация не найдена или недоступна")

    with patch.object(ModuleAccessService, "ensure_module", new=AsyncMock(return_value=None)):
        app.dependency_overrides[org_access.require_org_access] = _deny_org_access
        try:
            response = await client.post(f"/api/v1/cockpit/orgs/{foreign_org}/share")
        finally:
            app.dependency_overrides.pop(org_access.require_org_access, None)
    assert response.status_code == 403


@pytest.mark.asyncio
async def test_cockpit_share_returns_public_url_and_ttl(
    client: AsyncClient, app: FastAPI, sample_user_model
) -> None:
    org_id = uuid4()
    session = AsyncMock()
    session.commit = AsyncMock()
    session.add = MagicMock()

    async def _session_override():
        yield session

    async def _allow_org_access(org_id, user=None, session=None):
        return org_access.OrgAccessContext(user_id=sample_user_model.id, organization_id=org_id)

    app.dependency_overrides[get_session] = _session_override
    app.dependency_overrides[org_access.require_org_access] = _allow_org_access
    with patch.object(ModuleAccessService, "ensure_module", new=AsyncMock(return_value=None)):
        try:
            response = await client.post(f"/api/v1/cockpit/orgs/{org_id}/share")
        finally:
            app.dependency_overrides.pop(get_session, None)
            app.dependency_overrides.pop(org_access.require_org_access, None)
    assert response.status_code == 200
    body = response.json()
    assert "/api/v1/public/cockpit-reports/" in body["public_url"]
    assert body.get("expires_at")
    session.add.assert_called()
    session.commit.assert_awaited()


@pytest.mark.asyncio
async def test_public_cockpit_expired_token_returns_404(client: AsyncClient, app: FastAPI) -> None:
    from datetime import timedelta

    from application.cockpit.share import _utc_now_naive

    token = MagicMock()
    token.token = "expired-cockpit"
    token.resource_type = "cockpit"
    token.resource_id = uuid4()
    token.expires_at = _utc_now_naive() - timedelta(days=1)

    session = AsyncMock()
    session.execute = AsyncMock(return_value=_scalar_result(token))

    async def _session_override():
        yield session

    app.dependency_overrides[get_session] = _session_override
    try:
        response = await client.get("/api/v1/public/cockpit-reports/expired-cockpit")
    finally:
        app.dependency_overrides.pop(get_session, None)
    assert response.status_code == 404


@pytest.mark.asyncio
async def test_public_cockpit_invalid_token_returns_404(client: AsyncClient, app: FastAPI) -> None:
    session = AsyncMock()
    session.execute = AsyncMock(return_value=_scalar_result(None))

    async def _session_override():
        yield session

    app.dependency_overrides[get_session] = _session_override
    try:
        response = await client.get("/api/v1/public/cockpit-reports/missing-token")
    finally:
        app.dependency_overrides.pop(get_session, None)
    assert response.status_code == 404


@pytest.mark.asyncio
async def test_public_cockpit_snapshot_omits_pii(
    client: AsyncClient, app: FastAPI, sample_user_model, monkeypatch
) -> None:
    from datetime import timedelta

    from application.cockpit.share import _utc_now_naive
    from domains.ot.infrastructure.persistence import cockpit_public_share as share_mod

    org_id = uuid4()
    token = MagicMock()
    token.token = "live-cockpit"
    token.resource_type = "cockpit"
    token.resource_id = org_id
    token.expires_at = _utc_now_naive() + timedelta(days=7)

    org = OrganizationModel(id=org_id, owner_user_id=sample_user_model.id, name="Завод")
    session = AsyncMock()
    session.execute = AsyncMock(side_effect=[_scalar_result(token), _scalar_result(org)])

    async def _session_override():
        yield session

    monkeypatch.setattr(
        share_mod,
        "materialize_org_radar",
        AsyncMock(
            return_value={
                "organization_id": str(org_id),
                "global_index": 70,
                "weights_note": "equal_weights_no_config_rules",
                "directions": {
                    "training": {
                        "value": 70,
                        "status": "warning",
                        "weight": 1,
                        "metrics": {"blocked_employee_count": 2},
                    }
                },
                "problems": [],
                "expense_forecast": {"status": "no_data"},
            }
        ),
    )
    monkeypatch.setattr(
        share_mod,
        "materialize_feed",
        AsyncMock(
            return_value={
                "days": 90,
                "events": [
                    {
                        "id": "e1",
                        "occurred_at": "2026-12-01T00:00:00+00:00",
                        "kind": "incident",
                        "title": "Травма Иванова",
                        "organization_id": str(org_id),
                    }
                ],
            }
        ),
    )

    app.dependency_overrides[get_session] = _session_override
    try:
        response = await client.get("/api/v1/public/cockpit-reports/live-cockpit")
    finally:
        app.dependency_overrides.pop(get_session, None)
    assert response.status_code == 200
    body = response.json()
    assert body["organization_name"] == "Завод"
    assert "metrics" not in body["radar"]["directions"]["training"]
    event = body["feed"]["events"][0]
    assert event["kind"] == "incident"
    assert "title" not in event
    assert "employee_id" not in event
    assert "id" not in event
