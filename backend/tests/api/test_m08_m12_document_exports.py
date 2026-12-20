"""Экспорт Word/Excel М08, М11, М12: краткая выгрузка в files."""

from __future__ import annotations

from unittest.mock import AsyncMock, MagicMock, patch
from uuid import uuid4

import pytest
from fastapi import FastAPI
from httpx import AsyncClient

from domains.ot.infrastructure.models import (
    MedicalCampaignModel,
    OrganizationModel,
    PpeIssueModel,
    SoutWorkplaceModel,
)
from domains.ot.infrastructure.persistence.module_access import ModuleAccessService
from infrastructure.postgres.session import get_session


def _scalar_result(value):
    r = MagicMock()
    r.scalar_one_or_none.return_value = value
    return r


def _scalars_iterable(values):
    r = MagicMock()
    r.scalars.return_value = values
    return r


class _FileRef:
    def __init__(self, file_id) -> None:
        self.id = file_id
        self.size_bytes = 200
        self.mime_type = "application/octet-stream"


@pytest.mark.asyncio
@pytest.mark.parametrize(
    "path_suffix,template_code",
    [
        ("documents/word", "medical.campaign_word"),
        ("documents/excel", "medical.campaign_xlsx"),
    ],
)
async def test_medical_campaign_document_export(
    client: AsyncClient,
    app: FastAPI,
    sample_user_model,
    monkeypatch,
    path_suffix: str,
    template_code: str,
) -> None:
    org_id = uuid4()
    campaign_id = uuid4()
    org = OrganizationModel(id=org_id, owner_user_id=sample_user_model.id, name="Org")
    campaign = MedicalCampaignModel(
        id=campaign_id,
        organization_id=org_id,
        owner_user_id=sample_user_model.id,
        title="Периодический осмотр",
        status="draft",
        campaign_year=2026,
        campaign_kind="periodic",
        workflow_status="draft",
        payload={},
    )
    file_id = uuid4()
    session = AsyncMock()
    session.execute = AsyncMock(
        side_effect=[
            _scalar_result(org),
            _scalar_result(campaign),
            _scalars_iterable([]),
        ]
    )
    session.commit = AsyncMock()
    captured: dict = {}

    async def _save_rendered_document(*_args, **kwargs):
        captured.update(kwargs)
        return _FileRef(file_id)

    monkeypatch.setattr(
        "presentation.v1.medical.routers.FileAccessService.save_rendered_document",
        _save_rendered_document,
    )

    async def _session_override():
        yield session

    app.dependency_overrides[get_session] = _session_override
    try:
        with patch.object(ModuleAccessService, "ensure_module", new=AsyncMock(return_value=None)):
            response = await client.post(
                f"/api/v1/orgs/{org_id}/medical/{campaign_id}/{path_suffix}"
            )
    finally:
        app.dependency_overrides.pop(get_session, None)

    assert response.status_code == 200
    body = response.json()
    assert body["template_code"] == template_code
    assert str(file_id) in body["download_path"]
    assert captured["template_code"] == template_code
    assert captured["context"]["campaign_id"] == str(campaign_id)
    assert captured["context"]["employees"] == []


@pytest.mark.asyncio
@pytest.mark.parametrize(
    "path_suffix,template_code",
    [
        ("documents/word", "sout.workplace_word"),
        ("documents/excel", "sout.workplace_xlsx"),
    ],
)
async def test_sout_workplace_document_export(
    client: AsyncClient,
    app: FastAPI,
    sample_user_model,
    monkeypatch,
    path_suffix: str,
    template_code: str,
) -> None:
    org_id = uuid4()
    workplace_id = uuid4()
    org = OrganizationModel(id=org_id, owner_user_id=sample_user_model.id, name="Org")
    workplace = SoutWorkplaceModel(
        id=workplace_id,
        organization_id=org_id,
        owner_user_id=sample_user_model.id,
        title="Сварочный пост",
        status="active",
        workplace_number="12",
        factor_group=3,
        assessment_class=2,
        payload={},
    )
    file_id = uuid4()
    session = AsyncMock()
    session.execute = AsyncMock(
        side_effect=[
            _scalar_result(org),
            _scalar_result(workplace),
        ]
    )
    session.commit = AsyncMock()
    captured: dict = {}

    async def _save_rendered_document(*_args, **kwargs):
        captured.update(kwargs)
        return _FileRef(file_id)

    monkeypatch.setattr(
        "presentation.v1.sout.routers.FileAccessService.save_rendered_document",
        _save_rendered_document,
    )

    async def _session_override():
        yield session

    app.dependency_overrides[get_session] = _session_override
    try:
        with patch.object(ModuleAccessService, "ensure_module", new=AsyncMock(return_value=None)):
            response = await client.post(f"/api/v1/orgs/{org_id}/sout/{workplace_id}/{path_suffix}")
    finally:
        app.dependency_overrides.pop(get_session, None)

    assert response.status_code == 200
    body = response.json()
    assert body["template_code"] == template_code
    assert captured["template_code"] == template_code
    assert captured["context"]["workplace_id"] == str(workplace_id)
    assert captured["context"]["workplace_number"] == "12"


@pytest.mark.asyncio
@pytest.mark.parametrize(
    "path_suffix,template_code",
    [
        ("documents/word", "ppe.issue_word"),
        ("documents/excel", "ppe.issue_xlsx"),
    ],
)
async def test_ppe_issue_document_export(
    client: AsyncClient,
    app: FastAPI,
    sample_user_model,
    monkeypatch,
    path_suffix: str,
    template_code: str,
) -> None:
    org_id = uuid4()
    issue_id = uuid4()
    org = OrganizationModel(id=org_id, owner_user_id=sample_user_model.id, name="Org")
    issue = PpeIssueModel(
        id=issue_id,
        organization_id=org_id,
        owner_user_id=sample_user_model.id,
        title="Перчатки",
        status="issued",
        employee_id=None,
        etn_profession_code="123",
        ppe_norm_code="n1",
        wear_days=365,
        size_label="L",
        payload={},
    )
    file_id = uuid4()
    session = AsyncMock()
    session.execute = AsyncMock(
        side_effect=[
            _scalar_result(org),
            _scalar_result(issue),
        ]
    )
    session.commit = AsyncMock()
    captured: dict = {}

    async def _save_rendered_document(*_args, **kwargs):
        captured.update(kwargs)
        return _FileRef(file_id)

    monkeypatch.setattr(
        "presentation.v1.ppe.routers.FileAccessService.save_rendered_document",
        _save_rendered_document,
    )

    async def _session_override():
        yield session

    app.dependency_overrides[get_session] = _session_override
    try:
        with patch.object(ModuleAccessService, "ensure_module", new=AsyncMock(return_value=None)):
            response = await client.post(f"/api/v1/orgs/{org_id}/ppe/{issue_id}/{path_suffix}")
    finally:
        app.dependency_overrides.pop(get_session, None)

    assert response.status_code == 200
    body = response.json()
    assert body["template_code"] == template_code
    assert captured["template_code"] == template_code
    assert captured["context"]["issue_id"] == str(issue_id)
    assert captured["context"]["employee_name"] == ""
