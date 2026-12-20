"""API: истечение подписки, privacy, captcha заявок, audit_log admin."""

from __future__ import annotations

from datetime import UTC, datetime, timedelta
from unittest.mock import AsyncMock, MagicMock
from uuid import uuid4

import pytest
from fastapi import FastAPI
from httpx import AsyncClient

from core.config import settings
from infrastructure.captcha.verify import reset_captcha_store_for_tests
from domains.ot.infrastructure.models import (
    AuditChecklistItemModel,
    AuditLogModel,
    ConnectionRequestModel,
    DataSubjectRequestModel,
    FileObjectModel,
    ModuleDefinitionModel,
    OrganizationModel,
    SubscriptionModel,
    TariffModuleAccessModel,
    TariffPlanModel,
    UserProfileModel,
)
from infrastructure.files.local_storage import LocalFileStorage
from domains.ot.infrastructure.persistence.module_access import ModuleAccessService
from infrastructure.postgres.session import get_session


def _scalar_result(value):
    r = MagicMock()
    r.scalar_one_or_none.return_value = value
    return r


def _scalars_all(values):
    r = MagicMock()
    r.scalars.return_value.all.return_value = values
    return r


@pytest.mark.asyncio
async def test_active_subscription_past_period_end_blocks_module(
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
        response = await client.post(
            f"/api/v1/orgs/{org_id}/audits/sync",
            json={"items": []},
        )
    finally:
        app.dependency_overrides.pop(get_session, None)

    assert response.status_code == 403
    assert sub.status == "expired"
    session.commit.assert_awaited()


@pytest.mark.asyncio
async def test_subscription_me_marks_expired_when_period_end_passed(
    client: AsyncClient, app: FastAPI, sample_user_model
) -> None:
    yesterday = datetime.now(UTC).replace(tzinfo=None) - timedelta(days=1)
    sub = SubscriptionModel(
        user_id=sample_user_model.id,
        tariff_code="t10",
        status="active",
        period_end=yesterday,
        billing_period="month",
    )
    session = AsyncMock()
    session.commit = AsyncMock()
    session.execute = AsyncMock(side_effect=[_scalar_result(sub), _scalar_result(None)])

    async def _session_override():
        yield session

    app.dependency_overrides[get_session] = _session_override
    try:
        response = await client.get("/api/v1/subscription/me")
    finally:
        app.dependency_overrides.pop(get_session, None)

    assert response.status_code == 200
    assert response.json()["status"] == "expired"
    assert sub.status == "expired"


@pytest.mark.asyncio
async def test_privacy_request_persisted(
    client: AsyncClient, app: FastAPI, sample_user_model
) -> None:
    session = AsyncMock()
    session.add = MagicMock()
    session.commit = AsyncMock()
    session.refresh = AsyncMock()

    async def _fake_refresh(row: DataSubjectRequestModel) -> None:
        row.id = uuid4()

    session.refresh = AsyncMock(side_effect=_fake_refresh)

    async def _session_override():
        yield session

    app.dependency_overrides[get_session] = _session_override
    try:
        response = await client.post(
            "/api/v1/privacy/requests",
            json={"kind": "access", "email": "user@example.com", "text": "дайте копию"},
        )
    finally:
        app.dependency_overrides.pop(get_session, None)

    assert response.status_code == 201
    body = response.json()
    assert body["status"] == "accepted"
    assert body["id"]
    added = session.add.call_args[0][0]
    assert isinstance(added, DataSubjectRequestModel)
    assert added.contact_email == "user@example.com"
    session.commit.assert_awaited()


@pytest.mark.asyncio
async def test_privacy_consents_patch_saves_mailing(
    client: AsyncClient, app: FastAPI, sample_user_model
) -> None:
    profile = UserProfileModel(user_id=sample_user_model.id, mailing_opt_in=True)
    session = AsyncMock()
    session.execute = AsyncMock(return_value=_scalar_result(profile))
    session.add = MagicMock()
    session.commit = AsyncMock()
    session.refresh = AsyncMock()

    async def _session_override():
        yield session

    app.dependency_overrides[get_session] = _session_override
    try:
        response = await client.patch("/api/v1/privacy/me/consents?mailing_opt_in=false")
    finally:
        app.dependency_overrides.pop(get_session, None)

    assert response.status_code == 200
    assert response.json()["mailing_opt_in"] is False
    assert profile.mailing_opt_in is False
    session.commit.assert_awaited()


@pytest.mark.asyncio
async def test_lead_rejects_empty_captcha_when_enabled(
    client: AsyncClient, app: FastAPI, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(settings, "CAPTCHA_ENABLED", True)
    session = AsyncMock()
    session.add = MagicMock()

    async def _session_override():
        yield session

    app.dependency_overrides[get_session] = _session_override
    try:
        response = await client.post(
            "/api/v1/public/leads/connection",
            json={"contact_email": "lead@example.com", "captcha_token": ""},
        )
    finally:
        app.dependency_overrides.pop(get_session, None)

    assert response.status_code == 400
    session.add.assert_not_called()


@pytest.mark.asyncio
async def test_lead_accepts_stub_captcha_when_enabled(
    client: AsyncClient, app: FastAPI, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(settings, "CAPTCHA_ENABLED", True)
    monkeypatch.setattr(settings, "CAPTCHA_STUB_TOKEN", "ok-token")
    reset_captcha_store_for_tests()
    session = AsyncMock()
    session.add = MagicMock()
    session.commit = AsyncMock()

    async def _session_override():
        yield session

    app.dependency_overrides[get_session] = _session_override
    try:
        response = await client.post(
            "/api/v1/public/leads/connection",
            json={
                "contact_email": "lead@example.com",
                "captcha_token": "ok-token",
                "policy_ack": True,
            },
        )
    finally:
        app.dependency_overrides.pop(get_session, None)

    assert response.status_code == 201
    session.commit.assert_awaited()


@pytest.mark.asyncio
async def test_lead_stores_tariff_preset_and_contact_fields(
    client: AsyncClient, app: FastAPI
) -> None:
    session = AsyncMock()
    session.add = MagicMock()
    session.commit = AsyncMock()

    async def _session_override():
        yield session

    app.dependency_overrides[get_session] = _session_override
    try:
        response = await client.post(
            "/api/v1/public/leads/connection",
            json={
                "contact_email": "lead@example.com",
                "policy_ack": True,
                "tariff_preset": "org-20",
                "organization_name": "Цех",
                "contact_method": "phone",
                "convenient_time": "утро",
                "org_count": 2,
            },
        )
    finally:
        app.dependency_overrides.pop(get_session, None)

    assert response.status_code == 201
    row = session.add.call_args[0][0]
    assert isinstance(row, ConnectionRequestModel)
    assert row.tariff_preset == "org-20"
    assert row.payload["organization_name"] == "Цех"
    assert row.payload["contact_method"] == "phone"
    assert row.payload["convenient_time"] == "утро"
    assert row.payload["org_count"] == 2


@pytest.mark.asyncio
async def test_admin_leads_include_saved_tariff(
    client: AsyncClient, app: FastAPI, sample_user_model
) -> None:
    sample_user_model.is_superuser = True
    lead = ConnectionRequestModel(
        id=uuid4(),
        contact_email="lead@example.com",
        tariff_preset="org-20",
        payload={"organization_name": "Цех", "contact_method": "phone", "org_count": 2},
        status="new",
        lead_kind="connection",
    )
    session = AsyncMock()
    session.execute = AsyncMock(side_effect=[_scalars_all([lead]), _scalars_all([])])

    async def _session_override():
        yield session

    app.dependency_overrides[get_session] = _session_override
    try:
        response = await client.get("/api/v1/admin/leads")
    finally:
        app.dependency_overrides.pop(get_session, None)

    assert response.status_code == 200
    row = response.json()["connection"][0]
    assert row["tariff_preset"] == "org-20"
    assert row["organization_name"] == "Цех"
    assert row["contact_method"] == "phone"
    assert row["org_count"] == 2


@pytest.mark.asyncio
async def test_admin_patch_checklist_penalties(
    client: AsyncClient, app: FastAPI, sample_user_model
) -> None:
    sample_user_model.is_superuser = True
    item_id = uuid4()
    row = AuditChecklistItemModel(
        id=item_id,
        text="Пункт со штрафом",
        industry_block="general",
        penalties={"dl": 1},
    )
    session = AsyncMock()
    session.add = MagicMock()
    session.commit = AsyncMock()
    session.refresh = AsyncMock()
    session.execute = AsyncMock(return_value=_scalar_result(row))

    async def _session_override():
        yield session

    app.dependency_overrides[get_session] = _session_override
    try:
        response = await client.patch(
            f"/api/v1/admin/audit-checklist/{item_id}",
            json={"penalties": {"dl": 4, "ip": 5, "ul": 6}},
        )
    finally:
        app.dependency_overrides.pop(get_session, None)

    assert response.status_code == 200
    assert response.json()["penalties"] == {"dl": 4, "ip": 5, "ul": 6}
    assert row.penalties == {"dl": 4, "ip": 5, "ul": 6}


@pytest.mark.asyncio
async def test_admin_activate_writes_audit_log(
    client: AsyncClient, app: FastAPI, sample_user_model
) -> None:
    sample_user_model.is_superuser = True
    target_user = uuid4()
    session = AsyncMock()
    session.add = MagicMock()
    session.commit = AsyncMock()
    session.execute = AsyncMock(return_value=_scalar_result(None))

    async def _session_override():
        yield session

    app.dependency_overrides[get_session] = _session_override
    try:
        response = await client.post(
            "/api/v1/admin/subscription/activate",
            json={"user_id": str(target_user), "tariff_code": "t10"},
        )
    finally:
        app.dependency_overrides.pop(get_session, None)

    assert response.status_code == 200
    audit_rows = [c[0][0] for c in session.add.call_args_list if isinstance(c[0][0], AuditLogModel)]
    assert len(audit_rows) == 1
    assert audit_rows[0].action == "admin.subscription.activate"
    assert audit_rows[0].entity_id == str(target_user)


@pytest.mark.asyncio
async def test_admin_delete_checklist_writes_audit(
    client: AsyncClient, app: FastAPI, sample_user_model
) -> None:
    from domains.ot.infrastructure.models import AuditChecklistItemModel

    sample_user_model.is_superuser = True
    item_id = uuid4()
    row = AuditChecklistItemModel(
        id=item_id,
        text="Пункт к удалению",
        industry_block="general",
        penalties={},
    )
    session = AsyncMock()
    session.delete = AsyncMock()
    session.commit = AsyncMock()
    session.execute = AsyncMock(return_value=_scalar_result(row))

    async def _session_override():
        yield session

    app.dependency_overrides[get_session] = _session_override
    try:
        response = await client.delete(f"/api/v1/admin/audit-checklist/{item_id}")
    finally:
        app.dependency_overrides.pop(get_session, None)

    assert response.status_code == 200
    assert response.json()["deleted"] is True
    session.delete.assert_called_once_with(row)
    audit_rows = [c[0][0] for c in session.add.call_args_list if isinstance(c[0][0], AuditLogModel)]
    assert len(audit_rows) == 1
    assert audit_rows[0].action == "admin.audit_checklist.delete"
    assert audit_rows[0].entity_id == str(item_id)


@pytest.mark.asyncio
async def test_download_own_file_ok_when_subscription_expired(
    client: AsyncClient, app: FastAPI, sample_user_model, tmp_path, monkeypatch
) -> None:
    org_id = uuid4()
    file_id = uuid4()
    org = OrganizationModel(id=org_id, owner_user_id=sample_user_model.id, name="Org")
    storage = LocalFileStorage(base_path=str(tmp_path))
    storage_key = storage.save_bytes(b"expired-ok", suffix=".bin")
    file_row = FileObjectModel(
        id=file_id,
        organization_id=org_id,
        owner_user_id=sample_user_model.id,
        storage_key=storage_key,
        mime_type="application/octet-stream",
        size_bytes=len(b"expired-ok"),
    )
    from domains.ot.infrastructure.persistence.file_access import FileAccessService

    session = AsyncMock()
    session.execute = AsyncMock(side_effect=[_scalar_result(org), _scalar_result(file_row)])
    monkeypatch.setattr(
        "presentation.v1.files.routers.FileAccessService",
        lambda storage=storage: FileAccessService(storage=storage),
    )

    async def _session_override():
        yield session

    app.dependency_overrides[get_session] = _session_override
    try:
        response = await client.get(f"/api/v1/orgs/{org_id}/files/{file_id}")
    finally:
        app.dependency_overrides.pop(get_session, None)

    assert response.status_code == 200
    assert response.content == b"expired-ok"


@pytest.mark.asyncio
async def test_download_foreign_owned_file_forbidden(
    client: AsyncClient, app: FastAPI, sample_user_model, tmp_path, monkeypatch
) -> None:
    from domains.ot.infrastructure.persistence.file_access import FileAccessService

    org_id = uuid4()
    file_id = uuid4()
    org = OrganizationModel(id=org_id, owner_user_id=sample_user_model.id, name="Org")
    storage = LocalFileStorage(base_path=str(tmp_path))
    storage_key = storage.save_bytes(b"secret", suffix=".bin")
    file_row = FileObjectModel(
        id=file_id,
        organization_id=org_id,
        owner_user_id=uuid4(),
        storage_key=storage_key,
        mime_type="application/octet-stream",
        size_bytes=6,
    )
    session = AsyncMock()
    session.execute = AsyncMock(side_effect=[_scalar_result(org), _scalar_result(file_row)])
    monkeypatch.setattr(
        "presentation.v1.files.routers.FileAccessService",
        lambda storage=storage: FileAccessService(storage=storage),
    )

    async def _session_override():
        yield session

    app.dependency_overrides[get_session] = _session_override
    try:
        response = await client.get(f"/api/v1/orgs/{org_id}/files/{file_id}")
    finally:
        app.dependency_overrides.pop(get_session, None)

    assert response.status_code == 403


@pytest.mark.asyncio
async def test_activate_pending_reopens_module_after_renewal(
    client: AsyncClient, app: FastAPI, sample_user_model
) -> None:
    org_id = uuid4()
    org = OrganizationModel(id=org_id, owner_user_id=sample_user_model.id, name="Org")
    sub = SubscriptionModel(
        user_id=sample_user_model.id,
        tariff_code="t10",
        status="pending_activation",
        pending_tariff_code="t10",
        billing_period="month",
    )
    plan = TariffPlanModel(code="t10", includes_extended_modules=False, org_limit=10)
    plan.id = uuid4()
    mod = ModuleDefinitionModel(code="M05")
    mod.id = uuid4()
    access = TariffModuleAccessModel(tariff_plan_id=plan.id, module_id=mod.id, enabled=True)
    session = AsyncMock()
    session.commit = AsyncMock()
    session.execute = AsyncMock(return_value=_scalar_result(sub))

    async def _session_override():
        yield session

    app.dependency_overrides[get_session] = _session_override
    try:
        activate = await client.post("/api/v1/subscription/activate-pending")
    finally:
        app.dependency_overrides.pop(get_session, None)

    assert activate.status_code == 200
    assert sub.status == "active"
    assert sub.pending_tariff_code is None

    list_rows = MagicMock()
    list_rows.scalars.return_value = []
    session.execute = AsyncMock(
        side_effect=[
            _scalar_result(org),
            _scalar_result(sub),
            _scalar_result(mod),
            _scalar_result(plan),
            _scalar_result(access),
            list_rows,
        ]
    )

    app.dependency_overrides[get_session] = _session_override
    try:
        modules = await client.get(f"/api/v1/orgs/{org_id}/training")
    finally:
        app.dependency_overrides.pop(get_session, None)

    assert modules.status_code == 200


@pytest.mark.asyncio
async def test_module_access_expired_status_unit() -> None:
    user_id = uuid4()
    yesterday = datetime.now(UTC).replace(tzinfo=None) - timedelta(days=1)
    sub = SubscriptionModel(
        user_id=user_id,
        tariff_code="t10",
        status="active",
        period_end=yesterday,
    )
    session = AsyncMock()
    session.commit = AsyncMock()
    session.execute = AsyncMock(return_value=_scalar_result(sub))
    svc = ModuleAccessService(session)
    allowed = await svc.can_use_module(user_id, "M01")
    assert not allowed
    assert sub.status == "expired"
