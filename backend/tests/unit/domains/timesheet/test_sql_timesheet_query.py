from __future__ import annotations

from datetime import date
from unittest.mock import AsyncMock, MagicMock
from uuid import uuid4

import pytest

from domains.ot.infrastructure.models import TimesheetDayCellModel
from domains.ot.infrastructure.persistence.timesheet_query import SqlAlchemyTimesheetQueryPort


def _scalar_result(value):
    r = MagicMock()
    r.scalar_one_or_none.return_value = value
    return r


@pytest.mark.asyncio
async def test_employee_absent_on_time_code_without_flag() -> None:
    org_id = uuid4()
    emp_id = uuid4()
    cell = TimesheetDayCellModel(
        organization_id=org_id,
        employee_id=emp_id,
        cell_date=date(2026, 3, 1),
        time_code="Б",
        blocks_training=False,
    )
    session = AsyncMock()
    session.execute = AsyncMock(return_value=_scalar_result(cell))
    port = SqlAlchemyTimesheetQueryPort(session)
    absent = await port.employee_absent_on(org_id, emp_id, date(2026, 3, 1))
    assert absent is True
