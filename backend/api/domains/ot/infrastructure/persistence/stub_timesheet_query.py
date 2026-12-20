"""Заглушка табеля до реализации М07."""

from __future__ import annotations

from datetime import date
from uuid import UUID

from domain.timesheet.ports import TimesheetQueryPort


class StubTimesheetQueryPort(TimesheetQueryPort):
    async def employee_absent_on(
        self, organization_id: UUID, employee_id: UUID, on_date: date
    ) -> bool:
        return False

    async def count_presence_shifts(
        self,
        organization_id: UUID,
        employee_id: UUID,
        *,
        from_date: date,
        to_date: date,
    ) -> int:
        return 0


default_timesheet_query_port = StubTimesheetQueryPort()
