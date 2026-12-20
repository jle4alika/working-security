"""P0: изоляция org, публичный audit, лимит организаций."""

from __future__ import annotations

from unittest.mock import AsyncMock, MagicMock
from uuid import uuid4

import pytest
from httpx import ASGITransport, AsyncClient

from api.app import app
from common.exceptions.errors import ForbiddenError
from domains.ot.infrastructure.persistence.module_access import ModuleAccessService
from domains.ot.infrastructure.persistence.organizations import OrganizationPolicy
from domains.ot.infrastructure.models import AuditInspectionModel, TariffPlanModel
from infrastructure.postgres.session import get_session
from presentation.v1.dependencies import org_access
from presentation.v1.dependencies.org_access import OrgAccessContext, require_org_access


@pytest.mark.asyncio
async def test_public_audit_invalid_token_returns_404():
    session = AsyncMock()
    token_result = MagicMock()
    token_result.scalar_one_or_none.return_value = None
    session.execute = AsyncMock(return_value=token_result)

    async def _session_override():
        yield session

    app.dependency_overrides[get_session] = _session_override
    try:
        async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
            r = await client.get("/api/v1/public/audit-reports/invalid-token-value")
        assert r.status_code == 404
        assert "detail" in r.json()
    finally:
        app.dependency_overrides.clear()


@pytest.mark.asyncio
async def test_public_audit_expired_token_returns_404():
    from datetime import timedelta

    from domains.ot.infrastructure.persistence.audit_public_share import utc_now_naive

    session = AsyncMock()
    token = MagicMock(spec=["resource_id", "expires_at", "resource_type"])
    token.resource_id = uuid4()
    token.expires_at = utc_now_naive() - timedelta(days=1)
    token.resource_type = "audit"

    def _scalar(value):
        result = MagicMock()
        result.scalar_one_or_none.return_value = value
        return result

    session.execute = AsyncMock(return_value=_scalar(token))

    async def _session_override():
        yield session

    app.dependency_overrides[get_session] = _session_override
    try:
        async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
            r = await client.get("/api/v1/public/audit-reports/expired-token")
        assert r.status_code == 404
    finally:
        app.dependency_overrides.clear()


@pytest.mark.asyncio
async def test_public_audit_orphan_token_returns_404():
    session = AsyncMock()
    token = MagicMock(spec=["resource_id", "expires_at", "resource_type"])
    token.resource_id = uuid4()
    token.expires_at = None
    token.resource_type = "audit"

    def _scalar(value):
        result = MagicMock()
        result.scalar_one_or_none.return_value = value
        return result

    session.execute = AsyncMock(
        side_effect=[
            _scalar(token),
            _scalar(None),
        ]
    )

    async def _session_override():
        yield session

    app.dependency_overrides[get_session] = _session_override
    try:
        async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
            r = await client.get("/api/v1/public/audit-reports/some-valid-looking-token")
        assert r.status_code == 404
    finally:
        app.dependency_overrides.clear()


@pytest.mark.acceptance
@pytest.mark.asyncio
async def test_foreign_org_module_list_returns_403(sample_user_model):
    from domains.users.infrastructure.auth import current_active_user
    from presentation.v1.dependencies import module_access

    foreign_org_id = uuid4()

    async def _user_override():
        return sample_user_model

    async def _deny_org_access(org_id, user=None, session=None):
        raise ForbiddenError("Организация не найдена или недоступна")

    async def _allow_module(user=None, session=None):
        return None

    app.dependency_overrides[current_active_user] = _user_override
    app.dependency_overrides[org_access.require_org_access] = _deny_org_access
    app.dependency_overrides[module_access.require_module("M01")] = _allow_module
    try:
        async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
            r = await client.get(f"/api/v1/orgs/{foreign_org_id}/audit")
        assert r.status_code == 403
    finally:
        app.dependency_overrides.clear()


@pytest.mark.asyncio
async def test_create_organization_org_limit_returns_403(client, monkeypatch):
    async def _blocked(*_args, **_kwargs):
        raise ForbiddenError("Достигнут лимит организаций по тарифу")

    monkeypatch.setattr(
        "application.organizations.service.guard_new_organization",
        _blocked,
    )
    r = await client.post("/api/v1/organizations", json={"name": "Шестая организация"})
    assert r.status_code == 403
    assert "лимит" in r.json()["detail"].lower()


@pytest.mark.asyncio
async def test_organization_policy_blocks_at_tariff_limit():
    user_id = uuid4()
    session = AsyncMock()

    sub = MagicMock()
    sub.tariff_code = "t5"
    sub.status = "active"
    plan = TariffPlanModel(
        code="t5",
        name="УРСОТ 5",
        org_limit=5,
        monthly_price=1,
        yearly_price=1,
    )

    def _scalar_factory(value):
        result = MagicMock()
        result.scalar_one_or_none.return_value = value
        return result

    def _count_factory(count: int):
        result = MagicMock()
        result.scalar_one.return_value = count
        return result

    session.execute = AsyncMock(
        side_effect=[
            MagicMock(),
            _scalar_factory(sub),
            _scalar_factory(sub),
            _scalar_factory(plan),
            _count_factory(5),
        ]
    )

    policy = OrganizationPolicy(session)
    with pytest.raises(ForbiddenError):
        await policy.ensure_can_create(user_id)
    assert session.execute.await_count >= 2


@pytest.mark.asyncio
async def test_module_audit_list_filters_by_owner_user_id(sample_user_model, monkeypatch):
    from domains.users.infrastructure.auth import current_active_user

    async def _user_override():
        return sample_user_model

    org_id = uuid4()
    other_owner = uuid4()
    visible = AuditInspectionModel(
        id=uuid4(),
        organization_id=org_id,
        owner_user_id=sample_user_model.id,
        title="Своя",
        status="active",
        payload={},
    )
    hidden = AuditInspectionModel(
        id=uuid4(),
        organization_id=org_id,
        owner_user_id=other_owner,
        title="Чужая",
        status="active",
        payload={},
    )

    captured_stmt: list[object] = []

    async def execute(stmt):
        captured_stmt.append(stmt)
        result = MagicMock()
        rows = [
            x
            for x in (visible, hidden)
            if x.organization_id == org_id and x.owner_user_id == sample_user_model.id
        ]
        result.scalars.return_value = iter(rows)
        return result

    session = MagicMock()
    session.execute = AsyncMock(side_effect=execute)

    async def _session_dep():
        yield session

    app.dependency_overrides[current_active_user] = _user_override
    app.dependency_overrides[get_session] = _session_dep
    app.dependency_overrides[org_access.require_org_access] = lambda: OrgAccessContext(
        user_id=sample_user_model.id,
        organization_id=org_id,
    )
    monkeypatch.setattr(ModuleAccessService, "ensure_module", AsyncMock(return_value=None))
    try:
        async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
            r = await client.get(f"/api/v1/orgs/{org_id}/audit")
        assert r.status_code == 200
        body = r.json()
        assert len(body) == 1
        assert body[0]["title"] == "Своя"
        assert captured_stmt, "ожидался select в list_audit"
        stmt_str = str(captured_stmt[0])
        assert "owner_user_id" in stmt_str
    finally:
        app.dependency_overrides.clear()
