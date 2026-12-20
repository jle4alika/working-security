"""Запись уже разобранных строк импорта в реестр одной организации."""

from __future__ import annotations

from dataclasses import dataclass
from uuid import UUID

from domain.employees.registry import (
    AbstractEmployeeRegistry,
    ImportEmployeeRow,
    StoredEmployee,
)


@dataclass(frozen=True)
class MaterializedEmployee:
    employee_id: UUID
    full_name: str


@dataclass(frozen=True)
class MaterializeEmployeesResult:
    created: tuple[MaterializedEmployee, ...]
    updated: tuple[MaterializedEmployee, ...]


def _norm(value: str | None) -> str:
    return (value or "").strip().lower()


def find_existing(known: list[StoredEmployee], row: ImportEmployeeRow) -> StoredEmployee | None:
    """Тот же человек: внешний id, иначе ФИО и дата рождения, иначе одно ФИО без ключей."""

    name = _norm(row.full_name)
    external = (row.external_id or "").strip()
    birth = (row.birth_date or "").strip()
    if external:
        for item in known:
            if (item.external_id or "").strip() == external:
                return item
        for item in known:
            if (
                _norm(item.full_name) == name
                and not (item.external_id or "").strip()
                and not (item.birth_date or "").strip()
            ):
                return item
        return None
    if birth:
        for item in known:
            if _norm(item.full_name) == name and (item.birth_date or "").strip() == birth:
                return item
        return None
    for item in known:
        if (
            _norm(item.full_name) == name
            and not (item.external_id or "").strip()
            and not (item.birth_date or "").strip()
        ):
            return item
    return None


async def materialize_parsed_employees(
    registry: AbstractEmployeeRegistry,
    *,
    organization_id: UUID,
    rows: list[ImportEmployeeRow],
) -> MaterializeEmployeesResult:
    """Создаёт новых работников и обновляет уже записанных в этой org.

    Повтор той же строки не плодит дубль: совпадение по табельному номеру
    или по ФИО (и дате рождения, если она есть в файле).
    """

    known = list(await registry.list_employees(organization_id))
    departments: dict[str, UUID] = {}
    created: list[MaterializedEmployee] = []
    updated: list[MaterializedEmployee] = []
    for row in rows:
        full_name = row.full_name.strip()
        if not full_name:
            continue
        department_id = await _department_id(
            registry,
            organization_id,
            row.department_name,
            departments,
        )
        position_title = (row.position_title or "").strip()
        external_id = (row.external_id or "").strip() or None
        birth_date = (row.birth_date or "").strip() or None
        match = find_existing(known, row)
        if match is None:
            employee_id = await registry.add_employee(
                organization_id,
                full_name=full_name,
                position_title=position_title,
                department_id=department_id,
                external_id=external_id,
                birth_date=birth_date,
            )
            known.append(
                StoredEmployee(
                    employee_id=employee_id,
                    full_name=full_name,
                    external_id=external_id,
                    birth_date=birth_date,
                )
            )
            created.append(MaterializedEmployee(employee_id=employee_id, full_name=full_name))
            continue
        await registry.update_employee(
            organization_id,
            match.employee_id,
            full_name=full_name,
            position_title=position_title,
            department_id=department_id,
            external_id=external_id or match.external_id,
            birth_date=birth_date or match.birth_date,
        )
        known = [
            (
                StoredEmployee(
                    employee_id=match.employee_id,
                    full_name=full_name,
                    external_id=external_id or match.external_id,
                    birth_date=birth_date or match.birth_date,
                )
                if item.employee_id == match.employee_id
                else item
            )
            for item in known
        ]
        updated.append(MaterializedEmployee(employee_id=match.employee_id, full_name=full_name))
    return MaterializeEmployeesResult(created=tuple(created), updated=tuple(updated))


async def _department_id(
    registry: AbstractEmployeeRegistry,
    organization_id: UUID,
    department_name: str | None,
    cache: dict[str, UUID],
) -> UUID | None:
    if not department_name or not department_name.strip():
        return None
    name = department_name.strip()
    key = name.lower()
    cached = cache.get(key)
    if cached is not None:
        return cached
    found = await registry.find_department_id(organization_id, name)
    if found is None:
        found = await registry.add_department(organization_id, name)
    cache[key] = found
    return found
