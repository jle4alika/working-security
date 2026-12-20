"""API М08: кампании медосмотра."""

from __future__ import annotations

from unittest.mock import AsyncMock, MagicMock, patch
from uuid import uuid4

import pytest
from fastapi import FastAPI
from httpx import AsyncClient

from domains.ot.infrastructure.models import MedicalCampaignModel, OrganizationModel
from domains.ot.infrastructure.persistence.module_access import ModuleAccessService
from infrastructure.postgres.session import get_session


def _scalar_result(value):
    r = MagicMock()
    r.scalar_one_or_none.return_value = value
    r.scalar_one.return_value = value
    return r


@pytest.mark.asyncio
async def test_activate_campaign_requires_year(
    client: AsyncClient, app: FastAPI, sample_user_model
) -> None:
    org_id = uuid4()
    campaign_id = uuid4()
    org = OrganizationModel(id=org_id, owner_user_id=sample_user_model.id, name="Org")
    campaign = MedicalCampaignModel(
        id=campaign_id,
        organization_id=org_id,
        owner_user_id=sample_user_model.id,
        title="2026",
        status="draft",
        payload={},
        campaign_year=None,
        workflow_status="draft",
    )
    session = AsyncMock()
    session.execute = AsyncMock(side_effect=[_scalar_result(org), _scalar_result(campaign)])

    async def _session_override():
        yield session

    app.dependency_overrides[get_session] = _session_override
    try:
        with patch.object(ModuleAccessService, "ensure_module", new=AsyncMock(return_value=None)):
            response = await client.post(
                f"/api/v1/orgs/{org_id}/medical/{campaign_id}/activate",
            )
    finally:
        app.dependency_overrides.pop(get_session, None)

    assert response.status_code == 400


@pytest.mark.asyncio
async def test_activate_campaign_success(
    client: AsyncClient, app: FastAPI, sample_user_model
) -> None:
    org_id = uuid4()
    campaign_id = uuid4()
    org = OrganizationModel(id=org_id, owner_user_id=sample_user_model.id, name="Org")
    campaign = MedicalCampaignModel(
        id=campaign_id,
        organization_id=org_id,
        owner_user_id=sample_user_model.id,
        title="2026",
        status="draft",
        payload={},
        campaign_year=2026,
        workflow_status="draft",
    )
    session = AsyncMock()
    session.execute = AsyncMock(
        side_effect=[
            _scalar_result(org),
            _scalar_result(campaign),
            _scalar_result(campaign),
        ]
    )
    session.commit = AsyncMock()
    session.refresh = AsyncMock()

    async def _session_override():
        yield session

    app.dependency_overrides[get_session] = _session_override
    try:
        with patch.object(ModuleAccessService, "ensure_module", new=AsyncMock(return_value=None)):
            response = await client.post(
                f"/api/v1/orgs/{org_id}/medical/{campaign_id}/activate",
            )
    finally:
        app.dependency_overrides.pop(get_session, None)

    assert response.status_code == 200
    assert response.json()["workflow_status"] == "active"
