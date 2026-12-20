"""Порт хранения кампаний медосмотра М08."""

from __future__ import annotations

from abc import ABC, abstractmethod
from uuid import UUID

from domain.medical.records import EmployeePreviewRecord, MedicalCampaignRecord


class AbstractMedicalStore(ABC):
    @abstractmethod
    async def get_owned_campaign(
        self, *, org_id: UUID, campaign_id: UUID, owner_user_id: UUID
    ) -> MedicalCampaignRecord | None: ...

    @abstractmethod
    async def save_campaign(self, record: MedicalCampaignRecord) -> MedicalCampaignRecord: ...

    @abstractmethod
    async def count_org_employees(self, *, org_id: UUID) -> int: ...

    @abstractmethod
    async def list_org_employee_previews(
        self, *, org_id: UUID, limit: int = 50
    ) -> list[EmployeePreviewRecord]: ...

    @abstractmethod
    async def commit(self) -> None: ...
