"""Чтение табеля для межмодульных портов (М07)."""

from __future__ import annotations

from datetime import date
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from domains.ot.infrastructure.models import TimesheetDayCellModel
from domain.timesheet.absence_codes import (
    PRESENCE_SHIFT_CODES,
    time_code_blocks_training,
)
from domain.timesheet.ports import TimesheetQueryPort


class SqlAlchemyTimesheetQueryPort(TimesheetQueryPort):
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def employee_absent_on(
        self, organization_id: UUID, employee_id: UUID, on_date: date
    ) -> bool:
        r = await self._session.execute(
            select(TimesheetDayCellModel).where(
                TimesheetDayCellModel.organization_id == organization_id,
                TimesheetDayCellModel.employee_id == employee_id,
                TimesheetDayCellModel.cell_date == on_date,
            )
        )
        row = r.scalar_one_or_none()
        if not row:
            return False
        if row.blocks_training:
            return True
        return time_code_blocks_training(row.time_code)

    async def count_presence_shifts(
        self,
        organization_id: UUID,
        employee_id: UUID,
        *,
        from_date: date,
        to_date: date,
    ) -> int:
        r = await self._session.execute(
            select(TimesheetDayCellModel).where(
                TimesheetDayCellModel.organization_id == organization_id,
                TimesheetDayCellModel.employee_id == employee_id,
                TimesheetDayCellModel.cell_date >= from_date,
                TimesheetDayCellModel.cell_date <= to_date,
            )
        )
        count = 0
        for cell in r.scalars().all():
            code = (cell.time_code or "").strip().upper()
            if code in PRESENCE_SHIFT_CODES:
                count += 1
        return count
