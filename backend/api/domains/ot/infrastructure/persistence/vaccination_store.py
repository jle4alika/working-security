"""SQL-хранилище событий прививок М09."""

from __future__ import annotations

from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from domain.vaccination.ports import AbstractVaccinationStore
from domain.vaccination.records import EmployeeNameRecord, VaccinationEventRecord
from domains.ot.infrastructure.models import EmployeeModel, VaccinationEventModel


def _event_record(row: VaccinationEventModel) -> VaccinationEventRecord:
    return VaccinationEventRecord(
        id=row.id,
        title=row.title,
        status=row.status,
        employee_id=row.employee_id,
        vaccine_code=row.vaccine_code,
        event_date=row.event_date,
        record_status=row.record_status,
        next_due_date=row.next_due_date,
        dose_number=row.dose_number,
        schedule_year=row.schedule_year,
        payload=dict(row.payload or {}),
    )


class SqlAlchemyVaccinationStore(AbstractVaccinationStore):
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def get_owned_event(
        self, *, org_id: UUID, event_id: UUID, owner_user_id: UUID
    ) -> VaccinationEventRecord | None:
        r = await self._session.execute(
            select(VaccinationEventModel).where(
                VaccinationEventModel.id == event_id,
                VaccinationEventModel.organization_id == org_id,
                VaccinationEventModel.owner_user_id == owner_user_id,
            )
        )
        row = r.scalar_one_or_none()
        return _event_record(row) if row else None

    async def list_owned_events(
        self, *, org_id: UUID, owner_user_id: UUID, employee_id: UUID | None = None
    ) -> list[VaccinationEventRecord]:
        stmt = select(VaccinationEventModel).where(
            VaccinationEventModel.organization_id == org_id,
            VaccinationEventModel.owner_user_id == owner_user_id,
        )
        if employee_id is not None:
            stmt = stmt.where(VaccinationEventModel.employee_id == employee_id)
        r = await self._session.execute(stmt)
        return [_event_record(x) for x in r.scalars()]

    async def get_org_employee(
        self, *, org_id: UUID, employee_id: UUID
    ) -> EmployeeNameRecord | None:
        r = await self._session.execute(
            select(EmployeeModel).where(
                EmployeeModel.id == employee_id,
                EmployeeModel.organization_id == org_id,
            )
        )
        row = r.scalar_one_or_none()
        if row is None:
            return None
        return EmployeeNameRecord(id=row.id, full_name=row.full_name)

    async def save_event(self, record: VaccinationEventRecord) -> VaccinationEventRecord:
        r = await self._session.execute(
            select(VaccinationEventModel).where(VaccinationEventModel.id == record.id)
        )
        row = r.scalar_one()
        row.title = record.title
        row.status = record.status
        row.employee_id = record.employee_id
        row.vaccine_code = record.vaccine_code
        row.event_date = record.event_date
        row.record_status = record.record_status
        row.next_due_date = record.next_due_date
        row.dose_number = record.dose_number
        row.schedule_year = record.schedule_year
        row.payload = record.payload
        await self._session.flush()
        await self._session.refresh(row)
        return _event_record(row)

    async def add_event(
        self,
        *,
        org_id: UUID,
        owner_user_id: UUID,
        record: VaccinationEventRecord,
    ) -> VaccinationEventRecord:
        row = VaccinationEventModel(
            id=record.id,
            organization_id=org_id,
            owner_user_id=owner_user_id,
            title=record.title,
            status=record.status,
            payload=record.payload,
            employee_id=record.employee_id,
            vaccine_code=record.vaccine_code,
            event_date=record.event_date,
            record_status=record.record_status,
            next_due_date=record.next_due_date,
            dose_number=record.dose_number,
            schedule_year=record.schedule_year,
        )
        self._session.add(row)
        await self._session.flush()
        return _event_record(row)

    async def commit(self) -> None:
        await self._session.commit()
