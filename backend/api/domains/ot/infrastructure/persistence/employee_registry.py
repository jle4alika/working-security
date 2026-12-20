"""SQL реестра работников и подразделений для импорта."""

from __future__ import annotations

from uuid import UUID, uuid4

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from common.exceptions.errors import NotFoundError
from domain.employees.registry import AbstractEmployeeRegistry, StoredEmployee
from domains.ot.infrastructure.models import DepartmentModel, EmployeeModel


class SqlEmployeeRegistry(AbstractEmployeeRegistry):
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def list_full_names(self, organization_id: UUID) -> list[str]:
        result = await self._session.execute(
            select(EmployeeModel.full_name).where(EmployeeModel.organization_id == organization_id)
        )
        return list(result.scalars().all())

    async def list_employees(self, organization_id: UUID) -> list[StoredEmployee]:
        result = await self._session.execute(
            select(EmployeeModel).where(EmployeeModel.organization_id == organization_id)
        )
        found: list[StoredEmployee] = []
        for row in result.scalars().all():
            meta = row.meta or {}
            external = meta.get("external_id")
            birth = meta.get("birth_date")
            found.append(
                StoredEmployee(
                    employee_id=row.id,
                    full_name=row.full_name,
                    external_id=str(external).strip() if external else None,
                    birth_date=str(birth).strip() if birth else None,
                )
            )
        return found

    async def find_department_id(self, organization_id: UUID, name: str) -> UUID | None:
        normalized = name.strip().lower()
        result = await self._session.execute(
            select(DepartmentModel).where(
                DepartmentModel.organization_id == organization_id,
                func.lower(DepartmentModel.name) == normalized,
            )
        )
        rows = result.scalars().all()
        if not rows:
            return None
        return rows[0].id

    async def add_department(self, organization_id: UUID, name: str) -> UUID:
        department = DepartmentModel(
            id=uuid4(),
            organization_id=organization_id,
            name=name.strip(),
        )
        self._session.add(department)
        return department.id

    async def add_employee(
        self,
        organization_id: UUID,
        *,
        full_name: str,
        position_title: str,
        department_id: UUID | None,
        external_id: str | None = None,
        birth_date: str | None = None,
    ) -> UUID:
        meta: dict[str, str] = {}
        if external_id:
            meta["external_id"] = external_id.strip()
        if birth_date:
            meta["birth_date"] = birth_date.strip()
        employee = EmployeeModel(
            id=uuid4(),
            organization_id=organization_id,
            department_id=department_id,
            full_name=full_name.strip(),
            position_title=(position_title or "").strip(),
            meta=meta,
        )
        self._session.add(employee)
        return employee.id

    async def update_employee(
        self,
        organization_id: UUID,
        employee_id: UUID,
        *,
        full_name: str,
        position_title: str,
        department_id: UUID | None,
        external_id: str | None,
        birth_date: str | None,
    ) -> None:
        result = await self._session.execute(
            select(EmployeeModel).where(EmployeeModel.organization_id == organization_id)
        )
        row = next(
            (item for item in result.scalars().all() if item.id == employee_id),
            None,
        )
        if row is None:
            raise NotFoundError("Работник не найден")
        if full_name.strip():
            row.full_name = full_name.strip()
        if position_title.strip():
            row.position_title = position_title.strip()
        if department_id is not None:
            row.department_id = department_id
        meta = dict(row.meta or {})
        if external_id:
            meta["external_id"] = external_id.strip()
        if birth_date:
            meta["birth_date"] = birth_date.strip()
        row.meta = meta
