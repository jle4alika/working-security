from __future__ import annotations

import calendar
from datetime import date
from uuid import UUID

from fastapi import APIRouter, Depends, Query
from pydantic import BaseModel, Field
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from common.exceptions.errors import AppError, NotFoundError
from domains.ot.infrastructure.models import (
    EmployeeModel,
    TimesheetDayCellModel,
    TimesheetMonthModel,
)
from domains.ot.infrastructure.persistence.file_access import FileAccessService
from domain.timesheet.absence_codes import time_code_blocks_training
from application.timesheet.t13_export import build_t13_day_rows, build_t13_render_context
from infrastructure.postgres.session import get_session
from presentation.v1.dependencies.module_access import require_module
from presentation.v1.dependencies.org_access import OrgAccessContext, require_org_access

T13_TEMPLATE_CODE = "timesheet.t13_xlsx"

router = APIRouter(tags=["timesheet"])


class TimesheetMonthPatchBody(BaseModel):
    title: str | None = Field(default=None, max_length=512)
    status: str | None = Field(default=None, max_length=64)
    year: int | None = Field(default=None, ge=2000, le=2100)
    month: int | None = Field(default=None, ge=1, le=12)
    payload: dict | None = None


class DayCellItem(BaseModel):
    employee_id: UUID
    cell_date: date
    time_code: str = Field(max_length=16)


class DayCellsBody(BaseModel):
    cells: list[DayCellItem] = Field(min_length=1, max_length=500)


def _month_json(row: TimesheetMonthModel) -> dict:
    return {
        "id": str(row.id),
        "title": row.title,
        "status": row.status,
        "year": row.year,
        "month": row.month,
        "payload": row.payload,
    }


async def _require_month(
    session: AsyncSession,
    *,
    org_id: UUID,
    month_id: UUID,
    owner_user_id: UUID,
) -> TimesheetMonthModel:
    r = await session.execute(
        select(TimesheetMonthModel).where(
            TimesheetMonthModel.id == month_id,
            TimesheetMonthModel.organization_id == org_id,
            TimesheetMonthModel.owner_user_id == owner_user_id,
        )
    )
    row = r.scalar_one_or_none()
    if not row:
        raise NotFoundError("Табель не найден")
    return row


@router.patch("/orgs/{org_id}/timesheet/{month_id}")
async def patch_timesheet_month(
    org_id: UUID,
    month_id: UUID,
    body: TimesheetMonthPatchBody,
    session: AsyncSession = Depends(get_session),
    ctx: OrgAccessContext = Depends(require_org_access),
    _=Depends(require_module("M07")),
):
    row = await _require_month(session, org_id=org_id, month_id=month_id, owner_user_id=ctx.user_id)
    if body.title is not None:
        row.title = body.title
    if body.status is not None:
        row.status = body.status
    if body.year is not None:
        row.year = body.year
    if body.month is not None:
        row.month = body.month
    if body.payload is not None:
        row.payload = body.payload
    await session.commit()
    await session.refresh(row)
    return _month_json(row)


@router.get("/orgs/{org_id}/timesheet/grid")
async def timesheet_grid(
    org_id: UUID,
    year: int = Query(..., ge=2000, le=2100),
    month: int = Query(..., ge=1, le=12),
    session: AsyncSession = Depends(get_session),
    _=Depends(require_org_access),
    __=Depends(require_module("M07")),
):
    last_day = calendar.monthrange(year, month)[1]
    start = date(year, month, 1)
    end = date(year, month, last_day)
    r = await session.execute(
        select(TimesheetDayCellModel).where(
            TimesheetDayCellModel.organization_id == org_id,
            TimesheetDayCellModel.cell_date >= start,
            TimesheetDayCellModel.cell_date <= end,
        )
    )
    return {
        "year": year,
        "month": month,
        "cells": [
            {
                "employee_id": str(c.employee_id),
                "cell_date": c.cell_date.isoformat(),
                "time_code": c.time_code,
                "blocks_training": c.blocks_training,
            }
            for c in r.scalars().all()
        ],
    }


@router.put("/orgs/{org_id}/timesheet/cells")
async def upsert_day_cells(
    org_id: UUID,
    body: DayCellsBody,
    session: AsyncSession = Depends(get_session),
    _=Depends(require_org_access),
    __=Depends(require_module("M07")),
):
    updated: list[dict] = []
    for item in body.cells:
        emp = await session.execute(
            select(EmployeeModel).where(
                EmployeeModel.id == item.employee_id,
                EmployeeModel.organization_id == org_id,
            )
        )
        if not emp.scalar_one_or_none():
            raise NotFoundError(f"Работник {item.employee_id} не найден")
        blocks = time_code_blocks_training(item.time_code)
        r = await session.execute(
            select(TimesheetDayCellModel).where(
                TimesheetDayCellModel.organization_id == org_id,
                TimesheetDayCellModel.employee_id == item.employee_id,
                TimesheetDayCellModel.cell_date == item.cell_date,
            )
        )
        row = r.scalar_one_or_none()
        if row:
            row.time_code = item.time_code
            row.blocks_training = blocks
        else:
            row = TimesheetDayCellModel(
                organization_id=org_id,
                employee_id=item.employee_id,
                cell_date=item.cell_date,
                time_code=item.time_code,
                blocks_training=blocks,
            )
            session.add(row)
        updated.append(
            {
                "employee_id": str(item.employee_id),
                "cell_date": item.cell_date.isoformat(),
                "time_code": item.time_code,
                "blocks_training": blocks,
            }
        )
    await session.commit()
    return {"updated": updated}


@router.get("/orgs/{org_id}/timesheet/export-t13")
async def export_t13(
    org_id: UUID,
    year: int = Query(..., ge=2000, le=2100),
    month: int = Query(..., ge=1, le=12),
    save_file: bool = Query(False, description="Сохранить xlsx в files и вернуть file_id"),
    session: AsyncSession = Depends(get_session),
    ctx: OrgAccessContext = Depends(require_org_access),
    _=Depends(require_module("M07")),
):
    last_day = calendar.monthrange(year, month)[1]
    start = date(year, month, 1)
    end = date(year, month, last_day)
    emps = await session.execute(
        select(EmployeeModel).where(EmployeeModel.organization_id == org_id)
    )
    employees = list(emps.scalars().all())
    if not employees:
        raise AppError("Нет работников для выгрузки Т-13")
    cells_r = await session.execute(
        select(TimesheetDayCellModel).where(
            TimesheetDayCellModel.organization_id == org_id,
            TimesheetDayCellModel.cell_date >= start,
            TimesheetDayCellModel.cell_date <= end,
        )
    )
    by_key: dict[tuple[UUID, date], TimesheetDayCellModel] = {}
    for c in cells_r.scalars().all():
        by_key[(c.employee_id, c.cell_date)] = c
    rows = build_t13_day_rows(
        year=year,
        month=month,
        employees=employees,
        cells_by_key=by_key,
    )
    render_context = build_t13_render_context(
        organization_id=org_id,
        year=year,
        month=month,
        rows=rows,
    )
    payload: dict = {
        "format": "t13_json_v1",
        "year": year,
        "month": month,
        "organization_id": str(org_id),
        "rows": rows,
        "template_code": T13_TEMPLATE_CODE,
        "xlsx_renderer": "openpyxl",
    }
    if save_file:
        file_access = FileAccessService()
        file_ref = await file_access.save_rendered_document(
            session,
            template_code=T13_TEMPLATE_CODE,
            owner_user_id=ctx.user_id,
            organization_id=org_id,
            context=render_context,
        )
        await session.commit()
        payload.update(
            {
                "file_id": str(file_ref.id),
                "size_bytes": file_ref.size_bytes,
                "mime_type": file_ref.mime_type,
                "download_path": f"/api/v1/orgs/{org_id}/files/{file_ref.id}",
            }
        )
    return payload
