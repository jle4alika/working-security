"""Порт записи реестра работников из уже разобранного импорта."""

from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass
from uuid import UUID


@dataclass(frozen=True)
class ImportEmployeeRow:
    """Строка, которую парсер уже достал из файла."""

    full_name: str
    position_title: str = ""
    department_name: str | None = None
    external_id: str | None = None
    birth_date: str | None = None


@dataclass(frozen=True)
class StoredEmployee:
    """Работник организации так, как его видит повторный импорт."""

    employee_id: UUID
    full_name: str
    external_id: str | None = None
    birth_date: str | None = None


class AbstractEmployeeRegistry(ABC):
    @abstractmethod
    async def list_full_names(self, organization_id: UUID) -> list[str]: ...

    @abstractmethod
    async def list_employees(self, organization_id: UUID) -> list[StoredEmployee]: ...

    @abstractmethod
    async def find_department_id(self, organization_id: UUID, name: str) -> UUID | None: ...

    @abstractmethod
    async def add_department(self, organization_id: UUID, name: str) -> UUID: ...

    @abstractmethod
    async def add_employee(
        self,
        organization_id: UUID,
        *,
        full_name: str,
        position_title: str,
        department_id: UUID | None,
        external_id: str | None = None,
        birth_date: str | None = None,
    ) -> UUID: ...

    @abstractmethod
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
    ) -> None: ...
