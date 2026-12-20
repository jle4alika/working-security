"""API М05: карточка работника, подразделения, табель-gate."""

from __future__ import annotations

from unittest.mock import AsyncMock, MagicMock, patch
from uuid import uuid4

import pytest
from fastapi import FastAPI
from httpx import AsyncClient

from domains.ot.infrastructure.models import DepartmentModel, EmployeeModel, OrganizationModel
from domains.ot.infrastructure.persistence.module_access import ModuleAccessService
from infrastructure.postgres.session import get_session


def _scalar_result(value):
    r = MagicMock()
    r.scalar_one_or_none.return_value = value
    return r


def _scalar_count(n: int):
    r = MagicMock()
    r.scalar_one.return_value = n
    return r


@pytest.mark.asyncio
async def test_get_employee_returns_card(
    client: AsyncClient, app: FastAPI, sample_user_model
) -> None:
    org_id = uuid4()
    emp_id = uuid4()
    org = OrganizationModel(id=org_id, owner_user_id=sample_user_model.id, name="Org")
    emp = EmployeeModel(
        id=emp_id,
        organization_id=org_id,
        full_name="Иванов И.И.",
        position_title="Слесарь",
        meta={},
    )
    session = AsyncMock()
    session.execute = AsyncMock(side_effect=[_scalar_result(org), _scalar_result(emp)])

    async def _session_override():
        yield session

    app.dependency_overrides[get_session] = _session_override
    try:
        with patch.object(ModuleAccessService, "ensure_module", new=AsyncMock(return_value=None)):
            response = await client.get(f"/api/v1/orgs/{org_id}/employees/{emp_id}")
    finally:
        app.dependency_overrides.pop(get_session, None)

    assert response.status_code == 200
    body = response.json()
    assert body["full_name"] == "Иванов И.И."
    assert body["position_title"] == "Слесарь"


@pytest.mark.asyncio
async def test_create_employee_duplicate_warning(
    client: AsyncClient, app: FastAPI, sample_user_model
) -> None:
    org_id = uuid4()
    org = OrganizationModel(id=org_id, owner_user_id=sample_user_model.id, name="Org")
    session = AsyncMock()
    session.execute = AsyncMock(side_effect=[_scalar_result(org), _scalar_count(1)])
    session.add = MagicMock()
    session.commit = AsyncMock()
    session.refresh = AsyncMock()

    async def _session_override():
        yield session

    app.dependency_overrides[get_session] = _session_override
    try:
        with patch.object(ModuleAccessService, "ensure_module", new=AsyncMock(return_value=None)):
            response = await client.post(
                f"/api/v1/orgs/{org_id}/employees",
                json={"full_name": "Петров П.П."},
            )
    finally:
        app.dependency_overrides.pop(get_session, None)

    assert response.status_code == 201
    assert response.json()["duplicate_warning"] is True


@pytest.mark.asyncio
async def test_training_eligibility_allowed_without_timesheet_cell(
    client: AsyncClient, app: FastAPI, sample_user_model
) -> None:
    org_id = uuid4()
    emp_id = uuid4()
    org = OrganizationModel(id=org_id, owner_user_id=sample_user_model.id, name="Org")
    emp = EmployeeModel(id=emp_id, organization_id=org_id, full_name="Сидоров", meta={})
    session = AsyncMock()
    session.execute = AsyncMock(
        side_effect=[_scalar_result(org), _scalar_result(emp), _scalar_result(None)]
    )

    async def _session_override():
        yield session

    app.dependency_overrides[get_session] = _session_override
    try:
        with patch.object(ModuleAccessService, "ensure_module", new=AsyncMock(return_value=None)):
            response = await client.get(
                f"/api/v1/orgs/{org_id}/employees/{emp_id}/training-eligibility",
                params={"on_date": "2026-03-01"},
            )
    finally:
        app.dependency_overrides.pop(get_session, None)

    assert response.status_code == 200
    body = response.json()
    assert body["allowed"] is True
    assert body["port_impl"] == "database"


@pytest.mark.asyncio
async def test_training_eligibility_blocked_on_absence_time_code_only(
    client: AsyncClient, app: FastAPI, sample_user_model
) -> None:
    org_id = uuid4()
    emp_id = uuid4()
    org = OrganizationModel(id=org_id, owner_user_id=sample_user_model.id, name="Org")
    emp = EmployeeModel(id=emp_id, organization_id=org_id, full_name="Сидоров", meta={})
    cell = MagicMock()
    cell.blocks_training = False
    cell.time_code = "ОТ"
    session = AsyncMock()
    session.execute = AsyncMock(
        side_effect=[_scalar_result(org), _scalar_result(emp), _scalar_result(cell)]
    )

    async def _session_override():
        yield session

    app.dependency_overrides[get_session] = _session_override
    try:
        with patch.object(ModuleAccessService, "ensure_module", new=AsyncMock(return_value=None)):
            response = await client.get(
                f"/api/v1/orgs/{org_id}/employees/{emp_id}/training-eligibility",
                params={"on_date": "2026-03-01"},
            )
    finally:
        app.dependency_overrides.pop(get_session, None)

    assert response.status_code == 200
    assert response.json()["allowed"] is False


@pytest.mark.asyncio
async def test_training_eligibility_blocked_on_timesheet_absence(
    client: AsyncClient, app: FastAPI, sample_user_model
) -> None:
    org_id = uuid4()
    emp_id = uuid4()
    org = OrganizationModel(id=org_id, owner_user_id=sample_user_model.id, name="Org")
    emp = EmployeeModel(id=emp_id, organization_id=org_id, full_name="Сидоров", meta={})
    cell = MagicMock()
    cell.blocks_training = True
    cell.time_code = "Н"
    session = AsyncMock()
    session.execute = AsyncMock(
        side_effect=[_scalar_result(org), _scalar_result(emp), _scalar_result(cell)]
    )

    async def _session_override():
        yield session

    app.dependency_overrides[get_session] = _session_override
    try:
        with patch.object(ModuleAccessService, "ensure_module", new=AsyncMock(return_value=None)):
            response = await client.get(
                f"/api/v1/orgs/{org_id}/employees/{emp_id}/training-eligibility",
                params={"on_date": "2026-03-01"},
            )
    finally:
        app.dependency_overrides.pop(get_session, None)

    assert response.status_code == 200
    body = response.json()
    assert body["allowed"] is False
    assert body["reason"] == "timesheet_absence"


@pytest.mark.asyncio
async def test_list_departments(client: AsyncClient, app: FastAPI, sample_user_model) -> None:
    org_id = uuid4()
    org = OrganizationModel(id=org_id, owner_user_id=sample_user_model.id, name="Org")
    dept = DepartmentModel(id=uuid4(), organization_id=org_id, name="Цех 1")
    list_rows = MagicMock()
    list_rows.scalars.return_value = [dept]
    session = AsyncMock()
    session.execute = AsyncMock(side_effect=[_scalar_result(org), list_rows])

    async def _session_override():
        yield session

    app.dependency_overrides[get_session] = _session_override
    try:
        with patch.object(ModuleAccessService, "ensure_module", new=AsyncMock(return_value=None)):
            response = await client.get(f"/api/v1/orgs/{org_id}/departments")
    finally:
        app.dependency_overrides.pop(get_session, None)

    assert response.status_code == 200
    assert response.json()[0]["name"] == "Цех 1"


@pytest.mark.asyncio
async def test_patch_employee_archived_flag(
    client: AsyncClient, app: FastAPI, sample_user_model
) -> None:
    org_id = uuid4()
    emp_id = uuid4()
    org = OrganizationModel(id=org_id, owner_user_id=sample_user_model.id, name="Org")
    emp = EmployeeModel(
        id=emp_id,
        organization_id=org_id,
        full_name="Иванов И.И.",
        position_title="Слесарь",
        meta={},
    )
    session = AsyncMock()
    session.execute = AsyncMock(side_effect=[_scalar_result(org), _scalar_result(emp)])
    session.commit = AsyncMock()
    session.refresh = AsyncMock()

    async def _session_override():
        yield session

    app.dependency_overrides[get_session] = _session_override
    try:
        with patch.object(ModuleAccessService, "ensure_module", new=AsyncMock(return_value=None)):
            response = await client.patch(
                f"/api/v1/orgs/{org_id}/employees/{emp_id}",
                json={"archived": True},
            )
    finally:
        app.dependency_overrides.pop(get_session, None)

    assert response.status_code == 200
    assert response.json()["archived"] is True


@pytest.mark.asyncio
async def test_get_employee_other_org_returns_404(
    client: AsyncClient, app: FastAPI, sample_user_model
) -> None:
    org_id = uuid4()
    emp_id = uuid4()
    org = OrganizationModel(id=org_id, owner_user_id=sample_user_model.id, name="Org")
    session = AsyncMock()
    session.execute = AsyncMock(side_effect=[_scalar_result(org), _scalar_result(None)])

    async def _session_override():
        yield session

    app.dependency_overrides[get_session] = _session_override
    try:
        with patch.object(ModuleAccessService, "ensure_module", new=AsyncMock(return_value=None)):
            response = await client.get(f"/api/v1/orgs/{org_id}/employees/{emp_id}")
    finally:
        app.dependency_overrides.pop(get_session, None)

    assert response.status_code == 404


@pytest.mark.asyncio
async def test_patch_department_name(client: AsyncClient, app: FastAPI, sample_user_model) -> None:
    org_id = uuid4()
    dept_id = uuid4()
    org = OrganizationModel(id=org_id, owner_user_id=sample_user_model.id, name="Org")
    dept = DepartmentModel(id=dept_id, organization_id=org_id, name="Цех 1")
    session = AsyncMock()
    session.execute = AsyncMock(side_effect=[_scalar_result(org), _scalar_result(dept)])
    session.commit = AsyncMock()
    session.refresh = AsyncMock()

    async def _session_override():
        yield session

    app.dependency_overrides[get_session] = _session_override
    try:
        with patch.object(ModuleAccessService, "ensure_module", new=AsyncMock(return_value=None)):
            response = await client.patch(
                f"/api/v1/orgs/{org_id}/departments/{dept_id}",
                json={"name": "Цех 2"},
            )
    finally:
        app.dependency_overrides.pop(get_session, None)

    assert response.status_code == 200
