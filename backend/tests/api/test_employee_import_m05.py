"""Импорт работников 1С — job API (заглушка)."""

from __future__ import annotations

from unittest.mock import AsyncMock, MagicMock, patch
from uuid import uuid4

import pytest
from fastapi import FastAPI
from httpx import AsyncClient

from domains.ot.infrastructure.models import EmployeeImportJobModel, OrganizationModel
from domains.ot.infrastructure.persistence.module_access import ModuleAccessService
from infrastructure.postgres.session import get_session


def _scalar_result(value):
    r = MagicMock()
    r.scalar_one_or_none.return_value = value
    return r


@pytest.mark.asyncio
async def test_create_employee_import_returns_job_id(
    client: AsyncClient, app: FastAPI, sample_user_model
) -> None:
    org_id = uuid4()
    job_id = uuid4()
    org = OrganizationModel(id=org_id, owner_user_id=sample_user_model.id, name="Org")
    session = AsyncMock()
    session.execute = AsyncMock(return_value=_scalar_result(org))
    session.add = MagicMock()
    session.commit = AsyncMock()
    session.refresh = AsyncMock()

    async def _refresh(obj):
        obj.id = job_id

    session.refresh.side_effect = _refresh

    async def _session_override():
        yield session

    app.dependency_overrides[get_session] = _session_override
    try:
        with patch.object(ModuleAccessService, "ensure_module", new=AsyncMock(return_value=None)):
            response = await client.post(
                f"/api/v1/orgs/{org_id}/employees/import",
                json={"title": "ЗУП декабрь", "source_type": "1c_zup"},
            )
    finally:
        app.dependency_overrides.pop(get_session, None)

    assert response.status_code == 202
    body = response.json()
    assert body["job_id"] == str(job_id)
    assert body["status"] == "queued"


@pytest.mark.asyncio
async def test_get_employee_import_job(
    client: AsyncClient, app: FastAPI, sample_user_model
) -> None:
    org_id = uuid4()
    job_id = uuid4()
    org = OrganizationModel(id=org_id, owner_user_id=sample_user_model.id, name="Org")
    job = EmployeeImportJobModel(
        id=job_id,
        organization_id=org_id,
        owner_user_id=sample_user_model.id,
        title="Импорт",
        status="queued",
        source_type="1c_zup",
        payload={"rows_count": 0},
    )
    session = AsyncMock()
    session.execute = AsyncMock(side_effect=[_scalar_result(org), _scalar_result(job)])

    async def _session_override():
        yield session

    app.dependency_overrides[get_session] = _session_override
    try:
        with patch.object(ModuleAccessService, "ensure_module", new=AsyncMock(return_value=None)):
            response = await client.get(f"/api/v1/orgs/{org_id}/employees/import/{job_id}")
    finally:
        app.dependency_overrides.pop(get_session, None)

    assert response.status_code == 200
    assert response.json()["job_id"] == str(job_id)
