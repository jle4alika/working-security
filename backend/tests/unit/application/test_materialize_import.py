"""Повторный импорт обновляет работника, а не создаёт второго."""

from __future__ import annotations

from uuid import UUID, uuid4

import pytest

from application.employees.materialize_import import materialize_parsed_employees
from domain.employees.registry import AbstractEmployeeRegistry, ImportEmployeeRow, StoredEmployee


class _FakeRegistry(AbstractEmployeeRegistry):
    def __init__(self, rows: list[StoredEmployee] | None = None) -> None:
        self.rows = list(rows or [])
        self.positions: dict[UUID, str] = {}

    async def list_full_names(self, organization_id: UUID) -> list[str]:
        del organization_id
        return [row.full_name for row in self.rows]

    async def list_employees(self, organization_id: UUID) -> list[StoredEmployee]:
        del organization_id
        return list(self.rows)

    async def find_department_id(self, organization_id: UUID, name: str) -> UUID | None:
        del organization_id, name
        return None

    async def add_department(self, organization_id: UUID, name: str) -> UUID:
        del organization_id, name
        return uuid4()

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
        del organization_id, department_id
        employee_id = uuid4()
        self.rows.append(
            StoredEmployee(
                employee_id=employee_id,
                full_name=full_name,
                external_id=external_id,
                birth_date=birth_date,
            )
        )
        self.positions[employee_id] = position_title
        return employee_id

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
        del organization_id, department_id
        if position_title:
            self.positions[employee_id] = position_title
        self.rows = [
            (
                StoredEmployee(
                    employee_id=row.employee_id,
                    full_name=full_name or row.full_name,
                    external_id=external_id or row.external_id,
                    birth_date=birth_date or row.birth_date,
                )
                if row.employee_id == employee_id
                else row
            )
            for row in self.rows
        ]


@pytest.mark.asyncio
async def test_same_name_updates_and_external_id_stays_separate() -> None:
    org_id = uuid4()
    registry = _FakeRegistry()
    first = await materialize_parsed_employees(
        registry,
        organization_id=org_id,
        rows=[ImportEmployeeRow(full_name="Петров Пётр", position_title="Стажёр")],
    )
    assert len(first.created) == 1
    assert first.updated == ()

    second = await materialize_parsed_employees(
        registry,
        organization_id=org_id,
        rows=[ImportEmployeeRow(full_name="петров пётр", position_title="Инженер")],
    )
    assert second.created == ()
    assert len(second.updated) == 1
    assert registry.positions[second.updated[0].employee_id] == "Инженер"
    assert len(registry.rows) == 1

    split = await materialize_parsed_employees(
        registry,
        organization_id=org_id,
        rows=[
            ImportEmployeeRow(full_name="Петров Пётр", position_title="А", external_id="100"),
            ImportEmployeeRow(full_name="Петров Пётр", position_title="Б", external_id="200"),
        ],
    )
    assert len(split.created) == 1
    assert len(split.updated) == 1
    assert len(registry.rows) == 2


@pytest.mark.asyncio
async def test_same_name_different_birth_dates_are_two_people() -> None:
    org_id = uuid4()
    registry = _FakeRegistry()
    result = await materialize_parsed_employees(
        registry,
        organization_id=org_id,
        rows=[
            ImportEmployeeRow(full_name="Иванов Иван", birth_date="1980-01-01"),
            ImportEmployeeRow(full_name="Иванов Иван", birth_date="1990-02-02"),
        ],
    )
    assert len(result.created) == 2
    assert result.updated == ()
