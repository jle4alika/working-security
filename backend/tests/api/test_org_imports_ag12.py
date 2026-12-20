"""AG-12: единый фасад импортов, изоляция org, 404/400."""

from __future__ import annotations

import base64
from unittest.mock import AsyncMock, MagicMock, patch
from uuid import uuid4

import pytest
from fastapi import FastAPI
from httpx import AsyncClient

from domains.ot.infrastructure.persistence import employee_import_jobs as employee_jobs
from domains.ot.infrastructure.models import (
    DepartmentModel,
    EmployeeImportJobModel,
    EmployeeModel,
    OrganizationModel,
)
from domains.ot.infrastructure.persistence.module_access import ModuleAccessService
from infrastructure.postgres.session import get_session
from presentation.v1.dependencies import org_access


def _scalar_result(value):
    r = MagicMock()
    r.scalar_one_or_none.return_value = value
    return r


def _sample_csv_b64() -> str:
    content = "full_name,position_title\nИванов И.И.,Слесарь\n"
    return base64.b64encode(content.encode("utf-8")).decode("ascii")


@pytest.mark.asyncio
async def test_unknown_import_type_returns_404(
    client: AsyncClient, app: FastAPI, sample_user_model
) -> None:
    org_id = uuid4()
    org = OrganizationModel(id=org_id, owner_user_id=sample_user_model.id, name="Org")
    session = AsyncMock()
    session.execute = AsyncMock(return_value=_scalar_result(org))

    async def _session_override():
        yield session

    app.dependency_overrides[get_session] = _session_override
    try:
        with patch.object(ModuleAccessService, "ensure_module", new=AsyncMock(return_value=None)):
            response = await client.post(
                f"/api/v1/orgs/{org_id}/imports/sout_registry",
                json={"title": "Тест"},
            )
    finally:
        app.dependency_overrides.pop(get_session, None)

    assert response.status_code == 404


@pytest.mark.asyncio
async def test_zup_import_without_file_returns_400(
    client: AsyncClient, app: FastAPI, sample_user_model
) -> None:
    org_id = uuid4()
    org = OrganizationModel(id=org_id, owner_user_id=sample_user_model.id, name="Org")
    session = AsyncMock()
    session.execute = AsyncMock(return_value=_scalar_result(org))

    async def _session_override():
        yield session

    app.dependency_overrides[get_session] = _session_override
    try:
        with patch.object(ModuleAccessService, "ensure_module", new=AsyncMock(return_value=None)):
            response = await client.post(
                f"/api/v1/orgs/{org_id}/imports/zup_employees",
                json={"title": "ЗУП"},
            )
    finally:
        app.dependency_overrides.pop(get_session, None)

    assert response.status_code == 400
    assert "file_b64" in response.json()["detail"].lower()


@pytest.mark.asyncio
async def test_employees_excel_without_schema_returns_400(
    client: AsyncClient, app: FastAPI, sample_user_model, monkeypatch: pytest.MonkeyPatch
) -> None:
    org_id = uuid4()
    org = OrganizationModel(id=org_id, owner_user_id=sample_user_model.id, name="Org")
    session = AsyncMock()
    session.execute = AsyncMock(return_value=_scalar_result(org))

    def _no_schema() -> dict:
        from common.exceptions.errors import AppError

        raise AppError("Схема импорта не загружена")

    monkeypatch.setattr(employee_jobs, "_load_employees_excel_schema", _no_schema)

    async def _session_override():
        yield session

    app.dependency_overrides[get_session] = _session_override
    try:
        with patch.object(ModuleAccessService, "ensure_module", new=AsyncMock(return_value=None)):
            response = await client.post(
                f"/api/v1/orgs/{org_id}/imports/employees_excel",
                json={"title": "Excel", "file_b64": _sample_csv_b64()},
            )
    finally:
        app.dependency_overrides.pop(get_session, None)

    assert response.status_code == 400
    assert "схема" in response.json()["detail"].lower()


@pytest.mark.asyncio
async def test_create_zup_import_job_unified_path(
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
                f"/api/v1/orgs/{org_id}/imports/zup_employees",
                json={"title": "ЗУП", "file_b64": _sample_csv_b64()},
            )
    finally:
        app.dependency_overrides.pop(get_session, None)

    assert response.status_code == 202
    body = response.json()
    assert body["import_type"] == "zup_employees"
    assert body["job_id"] == str(job_id)


@pytest.mark.asyncio
async def test_get_import_job_unified_path(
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
        payload={"import_type": "zup_employees", "rows_count": 1},
    )
    session = AsyncMock()
    session.execute = AsyncMock(side_effect=[_scalar_result(org), _scalar_result(job)])

    async def _session_override():
        yield session

    app.dependency_overrides[get_session] = _session_override
    try:
        with patch.object(ModuleAccessService, "ensure_module", new=AsyncMock(return_value=None)):
            response = await client.get(f"/api/v1/orgs/{org_id}/imports/jobs/{job_id}")
    finally:
        app.dependency_overrides.pop(get_session, None)

    assert response.status_code == 200
    assert response.json()["import_type"] == "zup_employees"


@pytest.mark.asyncio
async def test_foreign_org_import_returns_403(
    client: AsyncClient, app: FastAPI, sample_user_model
) -> None:
    org_id = uuid4()

    async def _deny_org_access(org_id, user=None, session=None):
        from common.exceptions.errors import ForbiddenError

        raise ForbiddenError("Организация не найдена или недоступна")

    app.dependency_overrides[org_access.require_org_access] = _deny_org_access
    try:
        with patch.object(ModuleAccessService, "ensure_module", new=AsyncMock(return_value=None)):
            response = await client.post(
                f"/api/v1/orgs/{org_id}/imports/zup_employees",
                json={"title": "ЗУП", "file_b64": _sample_csv_b64()},
            )
    finally:
        app.dependency_overrides.pop(org_access.require_org_access, None)

    assert response.status_code == 403


class _Rows:
    def __init__(self, rows: list) -> None:
        self._rows = rows

    def scalar_one_or_none(self):
        if not self._rows:
            return None
        if len(self._rows) > 1:
            raise AssertionError(f"expected 0 or 1 row, got {len(self._rows)}")
        return self._rows[0]

    def scalars(self):
        return self

    def all(self):
        return list(self._rows)

    def __iter__(self):
        return iter(self._rows)


def _bound(params: dict, prefix: str):
    for key, value in params.items():
        if key == prefix or key.startswith(f"{prefix}_"):
            return value
    return None


class _OrgMemorySession:
    """Сессия в памяти: видит добавленные Employee/Department и фильтрует по org."""

    def __init__(self, *seed) -> None:
        self.items = list(seed)

    def add(self, obj) -> None:
        self.items.append(obj)

    async def commit(self) -> None:
        return None

    async def refresh(self, obj) -> None:
        if getattr(obj, "id", None) is None:
            obj.id = uuid4()

    async def execute(self, stmt):
        desc = stmt.column_descriptions[0]
        entity = desc.get("entity")
        column = desc.get("name")
        params = stmt.compile().params
        org_id = _bound(params, "organization_id")
        if entity is OrganizationModel:
            org_pk = _bound(params, "id")
            owner_id = _bound(params, "owner_user_id")
            rows = [
                item
                for item in self.items
                if isinstance(item, OrganizationModel)
                and item.id == org_pk
                and item.owner_user_id == owner_id
            ]
            return _Rows(rows)
        if entity is EmployeeModel and column == "full_name":
            names = [
                item.full_name
                for item in self.items
                if isinstance(item, EmployeeModel) and item.organization_id == org_id
            ]
            return _Rows(names)
        if entity is EmployeeModel:
            rows = [
                item
                for item in self.items
                if isinstance(item, EmployeeModel) and item.organization_id == org_id
            ]
            return _Rows(rows)
        if entity is DepartmentModel:
            wanted = _bound(params, "lower")
            rows = [
                item
                for item in self.items
                if isinstance(item, DepartmentModel)
                and item.organization_id == org_id
                and (wanted is None or item.name.strip().lower() == wanted)
            ]
            return _Rows(rows)
        return _Rows([])


def _registry_csv_b64() -> str:
    content = (
        "ФИО,Должность,Подразделение\n"
        "Петров Пётр Петрович,Инженер,Цех 1\n"
        "Сидорова Анна,Мастер,Цех 1\n"
    )
    return base64.b64encode(content.encode("utf-8")).decode("ascii")


@pytest.mark.asyncio
async def test_zup_csv_appears_in_org_employees_not_in_foreign_org(
    client: AsyncClient, app: FastAPI, sample_user_model
) -> None:
    org_id = uuid4()
    foreign_org_id = uuid4()
    foreign_department_id = uuid4()
    org = OrganizationModel(id=org_id, owner_user_id=sample_user_model.id, name="Org")
    foreign = OrganizationModel(
        id=foreign_org_id, owner_user_id=sample_user_model.id, name="Foreign"
    )
    foreign_department = DepartmentModel(
        id=foreign_department_id,
        organization_id=foreign_org_id,
        name="Цех 1",
    )
    session = _OrgMemorySession(org, foreign, foreign_department)

    async def _session_override():
        yield session

    app.dependency_overrides[get_session] = _session_override
    try:
        with patch.object(ModuleAccessService, "ensure_module", new=AsyncMock(return_value=None)):
            created = await client.post(
                f"/api/v1/orgs/{org_id}/imports/zup_employees",
                json={"title": "ЗУП", "file_b64": _registry_csv_b64()},
            )
            own = await client.get(f"/api/v1/orgs/{org_id}/employees")
            foreign_emps = await client.get(f"/api/v1/orgs/{foreign_org_id}/employees")
            own_depts = await client.get(f"/api/v1/orgs/{org_id}/departments")
            foreign_depts = await client.get(f"/api/v1/orgs/{foreign_org_id}/departments")
    finally:
        app.dependency_overrides.pop(get_session, None)

    assert created.status_code == 202
    body = created.json()
    assert body["status"] == "completed"
    assert body["payload"]["created_count"] == 2
    assert body["payload"]["updated_count"] == 0

    assert own.status_code == 200
    employees = own.json()
    assert sorted(item["full_name"] for item in employees) == [
        "Петров Пётр Петрович",
        "Сидорова Анна",
    ]
    by_name = {item["full_name"]: item for item in employees}
    assert by_name["Петров Пётр Петрович"]["position_title"] == "Инженер"
    assert by_name["Сидорова Анна"]["position_title"] == "Мастер"
    assert own_depts.status_code == 200
    assert len(own_depts.json()) == 1
    assert own_depts.json()[0]["name"] == "Цех 1"
    assert own_depts.json()[0]["id"] != str(foreign_department_id)
    assert by_name["Петров Пётр Петрович"]["department_id"] == own_depts.json()[0]["id"]
    assert by_name["Сидорова Анна"]["department_id"] == own_depts.json()[0]["id"]

    assert foreign_emps.status_code == 200
    assert foreign_emps.json() == []
    assert foreign_depts.status_code == 200
    assert foreign_depts.json() == [{"id": str(foreign_department_id), "name": "Цех 1"}]


@pytest.mark.asyncio
async def test_zup_same_name_updates_employee_in_same_org(
    client: AsyncClient, app: FastAPI, sample_user_model
) -> None:
    org_id = uuid4()
    foreign_org_id = uuid4()
    org = OrganizationModel(id=org_id, owner_user_id=sample_user_model.id, name="Org")
    foreign = OrganizationModel(
        id=foreign_org_id, owner_user_id=sample_user_model.id, name="Foreign"
    )
    existing = EmployeeModel(
        id=uuid4(),
        organization_id=org_id,
        full_name="петров пётр петрович",
        position_title="Старая",
        meta={},
    )
    session = _OrgMemorySession(org, foreign, existing)
    content = "ФИО,Должность\nПетров Пётр Петрович,Инженер\n"
    file_b64 = base64.b64encode(content.encode("utf-8")).decode("ascii")

    async def _session_override():
        yield session

    app.dependency_overrides[get_session] = _session_override
    try:
        with patch.object(ModuleAccessService, "ensure_module", new=AsyncMock(return_value=None)):
            created = await client.post(
                f"/api/v1/orgs/{org_id}/imports/zup_employees",
                json={"title": "ЗУП", "file_b64": file_b64},
            )
            own = await client.get(f"/api/v1/orgs/{org_id}/employees")
            foreign_emps = await client.get(f"/api/v1/orgs/{foreign_org_id}/employees")
    finally:
        app.dependency_overrides.pop(get_session, None)

    assert created.status_code == 202
    payload = created.json()["payload"]
    assert payload["created_count"] == 0
    assert payload["updated_count"] == 1
    assert own.status_code == 200
    employees = own.json()
    assert len(employees) == 1
    assert employees[0]["full_name"] == "Петров Пётр Петрович"
    assert employees[0]["position_title"] == "Инженер"
    assert foreign_emps.status_code == 200
    assert foreign_emps.json() == []
