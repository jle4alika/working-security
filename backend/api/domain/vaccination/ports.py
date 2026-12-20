"""Порт хранения событий прививок М09."""

from __future__ import annotations

from abc import ABC, abstractmethod
from uuid import UUID

from domain.vaccination.records import EmployeeNameRecord, VaccinationEventRecord


class AbstractVaccinationStore(ABC):
    @abstractmethod
    async def get_owned_event(
        self, *, org_id: UUID, event_id: UUID, owner_user_id: UUID
    ) -> VaccinationEventRecord | None: ...

    @abstractmethod
    async def list_owned_events(
        self, *, org_id: UUID, owner_user_id: UUID, employee_id: UUID | None = None
    ) -> list[VaccinationEventRecord]: ...

    @abstractmethod
    async def get_org_employee(
        self, *, org_id: UUID, employee_id: UUID
    ) -> EmployeeNameRecord | None: ...

    @abstractmethod
    async def save_event(self, record: VaccinationEventRecord) -> VaccinationEventRecord: ...

    @abstractmethod
    async def add_event(
        self,
        *,
        org_id: UUID,
        owner_user_id: UUID,
        record: VaccinationEventRecord,
    ) -> VaccinationEventRecord: ...

    @abstractmethod
    async def commit(self) -> None: ...
