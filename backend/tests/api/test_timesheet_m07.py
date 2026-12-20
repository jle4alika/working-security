"""API М07: сетка табеля, export T-13 hook."""

from __future__ import annotations

from datetime import date
from unittest.mock import AsyncMock, MagicMock, patch
from uuid import uuid4

import pytest
from fastapi import FastAPI
from httpx import AsyncClient

from domains.ot.infrastructure.models import EmployeeModel, OrganizationModel, TimesheetDayCellModel
from domains.ot.infrastructure.persistence.module_access import ModuleAccessService
from infrastructure.postgres.session import get_session


class _Scalars:
    def __init__(self, items: list) -> None:
        self._items = items

    def all(self) -> list:
        return self._items


def _scalar_result(value):
    r = MagicMock()
    r.scalar_one_or_none.return_value = value
    return r


def _list_result(items: list):
    r = MagicMock()
    r.scalars.return_value = _Scalars(items)
    return r


@pytest.mark.asyncio
async def test_timesheet_grid_returns_cells(
    client: AsyncClient, app: FastAPI, sample_user_model
) -> None:
    org_id = uuid4()
    org = OrganizationModel(id=org_id, owner_user_id=sample_user_model.id, name="Org")
    cell = TimesheetDayCellModel(
        organization_id=org_id,
        employee_id=uuid4(),
        cell_date=date(2026, 3, 2),
        time_code="Я",
        blocks_training=False,
    )
    session = AsyncMock()
    session.execute = AsyncMock(side_effect=[_scalar_result(org), _list_result([cell])])

    async def _session_override():
        yield session

    app.dependency_overrides[get_session] = _session_override
    try:
        with patch.object(ModuleAccessService, "ensure_module", new=AsyncMock(return_value=None)):
            response = await client.get(
                f"/api/v1/orgs/{org_id}/timesheet/grid",
                params={"year": 2026, "month": 3},
            )
    finally:
        app.dependency_overrides.pop(get_session, None)

    assert response.status_code == 200
    body = response.json()
    assert body["month"] == 3
    assert len(body["cells"]) == 1
    assert body["cells"][0]["time_code"] == "Я"


@pytest.mark.asyncio
async def test_export_t13_hook_shape(client: AsyncClient, app: FastAPI, sample_user_model) -> None:
    org_id = uuid4()
    emp_id = uuid4()
    org = OrganizationModel(id=org_id, owner_user_id=sample_user_model.id, name="Org")
    emp = EmployeeModel(id=emp_id, organization_id=org_id, full_name="Иванов", meta={})
    session = AsyncMock()
    session.execute = AsyncMock(
        side_effect=[_scalar_result(org), _list_result([emp]), _list_result([])]
    )

    async def _session_override():
        yield session

    app.dependency_overrides[get_session] = _session_override
    try:
        with patch.object(ModuleAccessService, "ensure_module", new=AsyncMock(return_value=None)):
            response = await client.get(
                f"/api/v1/orgs/{org_id}/timesheet/export-t13",
                params={"year": 2026, "month": 3},
            )
    finally:
        app.dependency_overrides.pop(get_session, None)

    assert response.status_code == 200
    body = response.json()
    assert body["format"] == "t13_json_v1"
    assert body["template_code"] == "timesheet.t13_xlsx"
    assert body["rows"][0]["full_name"] == "Иванов"
    assert len(body["rows"][0]["days"]) == 31
    assert "file_id" not in body


@pytest.mark.asyncio
async def test_export_t13_save_file_returns_file_meta(
    client: AsyncClient, app: FastAPI, sample_user_model, tmp_path, monkeypatch
) -> None:
    from domains.ot.infrastructure.persistence.file_access import FileAccessService
    from infrastructure.files.local_storage import LocalFileStorage

    org_id = uuid4()
    emp_id = uuid4()
    org = OrganizationModel(id=org_id, owner_user_id=sample_user_model.id, name="Org")
    emp = EmployeeModel(id=emp_id, organization_id=org_id, full_name="Иванов", meta={})
    session = AsyncMock()
    session.execute = AsyncMock(
        side_effect=[_scalar_result(org), _list_result([emp]), _list_result([])]
    )
    session.add = MagicMock()
    session.flush = AsyncMock()
    session.commit = AsyncMock()

    monkeypatch.setattr(
        "presentation.v1.timesheet.routers.FileAccessService",
        lambda: FileAccessService(storage=LocalFileStorage(base_path=str(tmp_path))),
    )

    async def _session_override():
        yield session

    app.dependency_overrides[get_session] = _session_override
    try:
        with patch.object(ModuleAccessService, "ensure_module", new=AsyncMock(return_value=None)):
            response = await client.get(
                f"/api/v1/orgs/{org_id}/timesheet/export-t13",
                params={"year": 2026, "month": 3, "save_file": "true"},
            )
    finally:
        app.dependency_overrides.pop(get_session, None)

    assert response.status_code == 200
    body = response.json()
    assert body["file_id"]
    assert body["download_path"].endswith(body["file_id"])
    assert body["mime_type"] == "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
