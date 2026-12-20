"""Экспорт Word/Excel М13, М16, М17 и админ audit-log / оператор."""

from __future__ import annotations

from datetime import date
from unittest.mock import AsyncMock, MagicMock, patch
from uuid import uuid4

import pytest
from fastapi import FastAPI
from httpx import AsyncClient

from domains.ot.infrastructure.models import (
    IncidentCaseModel,
    OrganizationModel,
    OtAnnualPlanModel,
    SfrYearCaseModel,
    UserProfileModel,
    AuditLogModel,
    WorkPermitModel,
)
from domains.ot.infrastructure.persistence.module_access import ModuleAccessService
from infrastructure.postgres.session import get_session


def _scalar_result(value):
    r = MagicMock()
    r.scalar_one_or_none.return_value = value
    return r


def _scalar_one_result(value):
    r = MagicMock()
    r.scalar_one.return_value = value
    return r


def _scalars_iterable(values):
    r = MagicMock()
    r.scalars.return_value = values
    return r


def _scalars_all(values):
    r = MagicMock()
    scalars = MagicMock()
    scalars.all.return_value = values
    r.scalars.return_value = scalars
    return r


@pytest.mark.asyncio
@pytest.mark.parametrize(
    "path_suffix,template_code",
    [
        ("documents/word", "incidents.incident_word"),
        ("documents/excel", "incidents.incident_xlsx"),
    ],
)
async def test_incident_document_export(
    client: AsyncClient,
    app: FastAPI,
    sample_user_model,
    monkeypatch,
    path_suffix: str,
    template_code: str,
) -> None:
    org_id = uuid4()
    case_id = uuid4()
    org = OrganizationModel(id=org_id, owner_user_id=sample_user_model.id, name="Org")
    case = IncidentCaseModel(
        id=case_id,
        organization_id=org_id,
        owner_user_id=sample_user_model.id,
        title="НС",
        status="active",
        case_kind="accident",
        workflow_status="registered",
        severity="medium",
        incident_date=date(2026, 1, 5),
        payload={},
    )
    file_id = uuid4()
    session = AsyncMock()
    session.execute = AsyncMock(
        side_effect=[
            _scalar_result(org),
            _scalar_result(case),
            _scalars_iterable([]),
        ]
    )
    session.commit = AsyncMock()

    class _FileRef:
        id = file_id
        size_bytes = 200
        mime_type = "application/octet-stream"

    captured: dict = {}

    async def _save_rendered_document(*_args, **kwargs):
        captured.update(kwargs)
        return _FileRef()

    monkeypatch.setattr(
        "presentation.v1.incidents.routers.FileAccessService.save_rendered_document",
        _save_rendered_document,
    )

    async def _session_override():
        yield session

    app.dependency_overrides[get_session] = _session_override
    try:
        with patch.object(ModuleAccessService, "ensure_module", new=AsyncMock(return_value=None)):
            response = await client.post(f"/api/v1/orgs/{org_id}/incidents/{case_id}/{path_suffix}")
    finally:
        app.dependency_overrides.pop(get_session, None)

    assert response.status_code == 200
    body = response.json()
    assert body["template_code"] == template_code
    assert str(file_id) in body["download_path"]
    assert captured["template_code"] == template_code
    assert captured["context"]["case_id"] == str(case_id)


@pytest.mark.asyncio
@pytest.mark.parametrize(
    "path_suffix,template_code",
    [
        ("documents/word", "work_permits.permit_word"),
        ("documents/excel", "work_permits.permit_xlsx"),
    ],
)
async def test_work_permit_document_export(
    client: AsyncClient,
    app: FastAPI,
    sample_user_model,
    monkeypatch,
    path_suffix: str,
    template_code: str,
) -> None:
    org_id = uuid4()
    permit_id = uuid4()
    org = OrganizationModel(id=org_id, owner_user_id=sample_user_model.id, name="Org")
    permit = WorkPermitModel(
        id=permit_id,
        organization_id=org_id,
        owner_user_id=sample_user_model.id,
        title="Работы на высоте",
        status="active",
        template_kind="general",
        workflow_status="draft",
        payload={},
    )
    file_id = uuid4()
    session = AsyncMock()
    session.execute = AsyncMock(
        side_effect=[
            _scalar_result(org),
            _scalar_result(permit),
            _scalars_iterable([]),
        ]
    )
    session.commit = AsyncMock()

    class _FileRef:
        id = file_id
        size_bytes = 200
        mime_type = "application/octet-stream"

    captured: dict = {}

    async def _save_rendered_document(*_args, **kwargs):
        captured.update(kwargs)
        return _FileRef()

    monkeypatch.setattr(
        "presentation.v1.work_permits.routers.FileAccessService.save_rendered_document",
        _save_rendered_document,
    )

    async def _session_override():
        yield session

    app.dependency_overrides[get_session] = _session_override
    try:
        with patch.object(ModuleAccessService, "ensure_module", new=AsyncMock(return_value=None)):
            response = await client.post(
                f"/api/v1/orgs/{org_id}/work_permits/{permit_id}/{path_suffix}"
            )
    finally:
        app.dependency_overrides.pop(get_session, None)

    assert response.status_code == 200
    body = response.json()
    assert body["template_code"] == template_code
    assert captured["template_code"] == template_code
    assert captured["context"]["permit_id"] == str(permit_id)


@pytest.mark.asyncio
async def test_operator_can_read_admin_audit_log(
    client: AsyncClient, app: FastAPI, sample_user_model
) -> None:
    sample_user_model.is_superuser = False
    profile = UserProfileModel(user_id=sample_user_model.id, is_operator=True)
    log_row = AuditLogModel(
        actor_user_id=sample_user_model.id,
        action="admin.test",
        entity_type="test",
        entity_id="1",
        payload={},
    )
    session = AsyncMock()
    session.execute = AsyncMock(
        side_effect=[
            _scalar_result(profile),
            _scalar_one_result(1),
            _scalars_all([log_row]),
        ]
    )

    async def _session_override():
        yield session

    app.dependency_overrides[get_session] = _session_override
    try:
        response = await client.get("/api/v1/admin/audit-log?limit=10&offset=0")
    finally:
        app.dependency_overrides.pop(get_session, None)

    assert response.status_code == 200
    data = response.json()
    assert data["total"] == 1
    assert data["items"][0]["action"] == "admin.test"


@pytest.mark.asyncio
async def test_operator_forbidden_on_admin_write(
    client: AsyncClient, app: FastAPI, sample_user_model
) -> None:
    sample_user_model.is_superuser = False
    profile = UserProfileModel(user_id=sample_user_model.id, is_operator=True)
    session = AsyncMock()
    session.execute = AsyncMock(return_value=_scalar_result(profile))

    async def _session_override():
        yield session

    app.dependency_overrides[get_session] = _session_override
    try:
        response = await client.post(
            "/api/v1/admin/sfr/activities",
            json={"code": "x", "title": "y"},
        )
    finally:
        app.dependency_overrides.pop(get_session, None)

    assert response.status_code == 403
