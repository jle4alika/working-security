"""API М06: программы, утверждение, стажировки."""

from __future__ import annotations

from unittest.mock import AsyncMock, MagicMock, patch
from uuid import uuid4

import pytest
from fastapi import FastAPI
from httpx import AsyncClient

from domains.ot.infrastructure.models import CurriculumProgramModel, OrganizationModel
from domains.ot.infrastructure.persistence.module_access import ModuleAccessService
from infrastructure.postgres.session import get_session


def _scalar_result(value):
    r = MagicMock()
    r.scalar_one_or_none.return_value = value
    return r


@pytest.mark.asyncio
async def test_approve_program_rejects_short_type_b(
    client: AsyncClient, app: FastAPI, sample_user_model
) -> None:
    org_id = uuid4()
    program_id = uuid4()
    org = OrganizationModel(id=org_id, owner_user_id=sample_user_model.id, name="Org")
    program = CurriculumProgramModel(
        id=program_id,
        organization_id=org_id,
        owner_user_id=sample_user_model.id,
        title="Программа Б",
        status="active",
        payload={},
        program_type="B",
        workflow_status="draft",
        total_hours=8,
        practice_percent=10,
    )
    session = AsyncMock()
    session.execute = AsyncMock(side_effect=[_scalar_result(org), _scalar_result(program)])

    async def _session_override():
        yield session

    app.dependency_overrides[get_session] = _session_override
    try:
        with patch.object(ModuleAccessService, "ensure_module", new=AsyncMock(return_value=None)):
            response = await client.post(
                f"/api/v1/orgs/{org_id}/curricula/{program_id}/approve",
            )
    finally:
        app.dependency_overrides.pop(get_session, None)

    assert response.status_code == 400


@pytest.mark.asyncio
async def test_approve_program_ok_when_requirements_met(
    client: AsyncClient, app: FastAPI, sample_user_model
) -> None:
    org_id = uuid4()
    program_id = uuid4()
    org = OrganizationModel(id=org_id, owner_user_id=sample_user_model.id, name="Org")
    program = CurriculumProgramModel(
        id=program_id,
        organization_id=org_id,
        owner_user_id=sample_user_model.id,
        title="Первая помощь",
        status="active",
        payload={},
        program_type="first_aid",
        workflow_status="draft",
        total_hours=8,
        practice_percent=50,
    )
    session = AsyncMock()
    session.execute = AsyncMock(side_effect=[_scalar_result(org), _scalar_result(program)])
    session.commit = AsyncMock()
    session.refresh = AsyncMock()

    async def _session_override():
        yield session

    app.dependency_overrides[get_session] = _session_override
    try:
        with patch.object(ModuleAccessService, "ensure_module", new=AsyncMock(return_value=None)):
            response = await client.post(
                f"/api/v1/orgs/{org_id}/curricula/{program_id}/approve",
            )
    finally:
        app.dependency_overrides.pop(get_session, None)

    assert response.status_code == 200
    assert response.json()["workflow_status"] == "approved"
