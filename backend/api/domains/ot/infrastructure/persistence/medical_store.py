"""SQL-хранилище кампаний медосмотра М08."""

from __future__ import annotations

from uuid import UUID

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from domain.medical.ports import AbstractMedicalStore
from domain.medical.records import EmployeePreviewRecord, MedicalCampaignRecord
from domains.ot.infrastructure.models import EmployeeModel, MedicalCampaignModel


def _campaign_record(row: MedicalCampaignModel) -> MedicalCampaignRecord:
    return MedicalCampaignRecord(
        id=row.id,
        title=row.title,
        status=row.status,
        campaign_year=row.campaign_year,
        campaign_kind=row.campaign_kind,
        workflow_status=row.workflow_status,
        payload=dict(row.payload or {}),
    )


class SqlAlchemyMedicalStore(AbstractMedicalStore):
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def get_owned_campaign(
        self, *, org_id: UUID, campaign_id: UUID, owner_user_id: UUID
    ) -> MedicalCampaignRecord | None:
        r = await self._session.execute(
            select(MedicalCampaignModel).where(
                MedicalCampaignModel.id == campaign_id,
                MedicalCampaignModel.organization_id == org_id,
                MedicalCampaignModel.owner_user_id == owner_user_id,
            )
        )
        row = r.scalar_one_or_none()
        return _campaign_record(row) if row else None

    async def save_campaign(self, record: MedicalCampaignRecord) -> MedicalCampaignRecord:
        r = await self._session.execute(
            select(MedicalCampaignModel).where(MedicalCampaignModel.id == record.id)
        )
        row = r.scalar_one()
        row.title = record.title
        row.status = record.status
        row.campaign_year = record.campaign_year
        row.campaign_kind = record.campaign_kind
        row.workflow_status = record.workflow_status
        row.payload = record.payload
        return _campaign_record(row)

    async def count_org_employees(self, *, org_id: UUID) -> int:
        total_r = await self._session.execute(
            select(func.count())
            .select_from(EmployeeModel)
            .where(EmployeeModel.organization_id == org_id)
        )
        return int(total_r.scalar_one())

    async def list_org_employee_previews(
        self, *, org_id: UUID, limit: int = 50
    ) -> list[EmployeePreviewRecord]:
        r = await self._session.execute(
            select(EmployeeModel).where(EmployeeModel.organization_id == org_id).limit(limit)
        )
        return [
            EmployeePreviewRecord(
                id=e.id,
                full_name=e.full_name,
                position_title=e.position_title or "",
            )
            for e in r.scalars()
        ]

    async def commit(self) -> None:
        await self._session.commit()
