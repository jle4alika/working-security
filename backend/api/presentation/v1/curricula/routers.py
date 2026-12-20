from __future__ import annotations

from datetime import date
from uuid import UUID

from fastapi import APIRouter, Depends, Query
from pydantic import BaseModel, Field
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from common.exceptions.errors import AppError, NotFoundError
from domain.curricula.program_rules import WORKFLOW_STATUSES, approval_blockers
from domains.ot.infrastructure.models import (
    CurriculumProgramModel,
    EmployeeModel,
    InternshipOrderModel,
)
from domains.ot.infrastructure.persistence.file_access import FileAccessService
from domains.ot.infrastructure.persistence.timesheet_query import SqlAlchemyTimesheetQueryPort
from infrastructure.postgres.session import get_session
from presentation.v1.dependencies.module_access import require_module
from presentation.v1.dependencies.org_access import OrgAccessContext, require_org_access

router = APIRouter(tags=["curricula"])


class ProgramPatchBody(BaseModel):
    title: str | None = Field(default=None, max_length=512)
    status: str | None = Field(default=None, max_length=64)
    program_type: str | None = Field(default=None, max_length=32)
    workflow_status: str | None = Field(default=None, max_length=32)
    total_hours: int | None = None
    practice_percent: int | None = None
    payload: dict | None = None


class InternshipBody(BaseModel):
    title: str = Field(min_length=1, max_length=512)
    employee_id: UUID
    program_id: UUID | None = None
    required_shifts: int = Field(default=2, ge=1, le=90)
    payload: dict = Field(default_factory=dict)


def _program_json(row: CurriculumProgramModel) -> dict:
    blockers = approval_blockers(
        program_type=row.program_type,
        total_hours=row.total_hours,
        practice_percent=row.practice_percent,
    )
    return {
        "id": str(row.id),
        "title": row.title,
        "status": row.status,
        "program_type": row.program_type,
        "workflow_status": row.workflow_status,
        "total_hours": row.total_hours,
        "practice_percent": row.practice_percent,
        "approval_blockers": blockers,
        "payload": row.payload,
    }


async def _require_program(
    session: AsyncSession,
    *,
    org_id: UUID,
    program_id: UUID,
    owner_user_id: UUID,
) -> CurriculumProgramModel:
    r = await session.execute(
        select(CurriculumProgramModel).where(
            CurriculumProgramModel.id == program_id,
            CurriculumProgramModel.organization_id == org_id,
            CurriculumProgramModel.owner_user_id == owner_user_id,
        )
    )
    row = r.scalar_one_or_none()
    if not row:
        raise NotFoundError("Программа не найдена")
    return row


async def _require_internship(
    session: AsyncSession,
    *,
    org_id: UUID,
    order_id: UUID,
    owner_user_id: UUID,
) -> InternshipOrderModel:
    r = await session.execute(
        select(InternshipOrderModel).where(
            InternshipOrderModel.id == order_id,
            InternshipOrderModel.organization_id == org_id,
            InternshipOrderModel.owner_user_id == owner_user_id,
        )
    )
    row = r.scalar_one_or_none()
    if not row:
        raise NotFoundError("Приказ о стажировке не найден")
    return row


@router.patch("/orgs/{org_id}/curricula/{program_id}")
async def patch_program(
    org_id: UUID,
    program_id: UUID,
    body: ProgramPatchBody,
    session: AsyncSession = Depends(get_session),
    ctx: OrgAccessContext = Depends(require_org_access),
    _=Depends(require_module("M06")),
):
    row = await _require_program(
        session, org_id=org_id, program_id=program_id, owner_user_id=ctx.user_id
    )
    if body.workflow_status is not None and body.workflow_status not in WORKFLOW_STATUSES:
        raise AppError(f"Недопустимый workflow_status: {body.workflow_status}")
    if body.title is not None:
        row.title = body.title
    if body.status is not None:
        row.status = body.status
    if body.program_type is not None:
        row.program_type = body.program_type
    if body.workflow_status is not None:
        row.workflow_status = body.workflow_status
    if body.total_hours is not None:
        row.total_hours = body.total_hours
    if body.practice_percent is not None:
        row.practice_percent = body.practice_percent
    if body.payload is not None:
        row.payload = body.payload
    await session.commit()
    await session.refresh(row)
    return _program_json(row)


@router.post("/orgs/{org_id}/curricula/{program_id}/approve")
async def approve_program(
    org_id: UUID,
    program_id: UUID,
    session: AsyncSession = Depends(get_session),
    ctx: OrgAccessContext = Depends(require_org_access),
    _=Depends(require_module("M06")),
):
    row = await _require_program(
        session, org_id=org_id, program_id=program_id, owner_user_id=ctx.user_id
    )
    blockers = approval_blockers(
        program_type=row.program_type,
        total_hours=row.total_hours,
        practice_percent=row.practice_percent,
    )
    if blockers:
        raise AppError("Программа не соответствует требованиям: " + "; ".join(blockers))
    row.workflow_status = "approved"
    await session.commit()
    await session.refresh(row)
    return _program_json(row)


@router.get("/orgs/{org_id}/curricula/internships")
async def list_internships(
    org_id: UUID,
    session: AsyncSession = Depends(get_session),
    ctx: OrgAccessContext = Depends(require_org_access),
    _=Depends(require_module("M06")),
):
    r = await session.execute(
        select(InternshipOrderModel).where(
            InternshipOrderModel.organization_id == org_id,
            InternshipOrderModel.owner_user_id == ctx.user_id,
        )
    )
    return [
        {
            "id": str(x.id),
            "title": x.title,
            "status": x.status,
            "employee_id": str(x.employee_id),
            "program_id": str(x.program_id) if x.program_id else None,
            "required_shifts": x.required_shifts,
            "payload": x.payload,
        }
        for x in r.scalars()
    ]


@router.post("/orgs/{org_id}/curricula/internships", status_code=201)
async def create_internship(
    org_id: UUID,
    body: InternshipBody,
    session: AsyncSession = Depends(get_session),
    ctx: OrgAccessContext = Depends(require_org_access),
    _=Depends(require_module("M06")),
):
    emp = await session.execute(
        select(EmployeeModel).where(
            EmployeeModel.id == body.employee_id,
            EmployeeModel.organization_id == org_id,
        )
    )
    if not emp.scalar_one_or_none():
        raise NotFoundError("Работник не найден")
    if body.program_id:
        await _require_program(
            session, org_id=org_id, program_id=body.program_id, owner_user_id=ctx.user_id
        )
    row = InternshipOrderModel(
        organization_id=org_id,
        owner_user_id=ctx.user_id,
        title=body.title,
        status="open",
        employee_id=body.employee_id,
        program_id=body.program_id,
        required_shifts=body.required_shifts,
        payload=body.payload,
    )
    session.add(row)
    await session.commit()
    await session.refresh(row)
    return {
        "id": str(row.id),
        "title": row.title,
        "status": row.status,
        "employee_id": str(row.employee_id),
        "program_id": str(row.program_id) if row.program_id else None,
        "required_shifts": row.required_shifts,
        "payload": row.payload,
    }


@router.get("/orgs/{org_id}/curricula/internships/{order_id}/shift-readiness")
async def internship_shift_readiness(
    org_id: UUID,
    order_id: UUID,
    from_date: date = Query(...),
    to_date: date = Query(...),
    session: AsyncSession = Depends(get_session),
    ctx: OrgAccessContext = Depends(require_org_access),
    _=Depends(require_module("M06")),
):
    order = await _require_internship(
        session, org_id=org_id, order_id=order_id, owner_user_id=ctx.user_id
    )
    port = SqlAlchemyTimesheetQueryPort(session)
    shifts = await port.count_presence_shifts(
        org_id, order.employee_id, from_date=from_date, to_date=to_date
    )
    ready = shifts >= order.required_shifts
    return {
        "order_id": str(order_id),
        "employee_id": str(order.employee_id),
        "required_shifts": order.required_shifts,
        "counted_shifts": shifts,
        "ready": ready,
        "from_date": from_date.isoformat(),
        "to_date": to_date.isoformat(),
    }


def _export_payload(org_id: UUID, template_code: str, file_ref) -> dict:
    return {
        "template_code": template_code,
        "file_id": str(file_ref.id),
        "size_bytes": file_ref.size_bytes,
        "mime_type": file_ref.mime_type,
        "download_path": f"/api/v1/orgs/{org_id}/files/{file_ref.id}",
    }


def _program_export_context(org_id: UUID, program: CurriculumProgramModel) -> dict:
    data = _program_json(program)
    return {
        "title": f"Программа: {program.title}",
        "program_title": program.title,
        "organization_id": str(org_id),
        "program_id": str(program.id),
        "program_type": program.program_type,
        "workflow_status": program.workflow_status,
        "status": program.status,
        "total_hours": program.total_hours,
        "practice_percent": program.practice_percent,
        "approval_blockers": data["approval_blockers"],
    }


async def _internship_export_context(
    session: AsyncSession,
    *,
    org_id: UUID,
    order: InternshipOrderModel,
) -> dict:
    employee_name = ""
    emp = await session.execute(
        select(EmployeeModel).where(
            EmployeeModel.id == order.employee_id,
            EmployeeModel.organization_id == org_id,
        )
    )
    row = emp.scalar_one_or_none()
    if row is not None:
        employee_name = row.full_name
    return {
        "title": f"Стажировка: {order.title}",
        "order_title": order.title,
        "organization_id": str(org_id),
        "order_id": str(order.id),
        "employee_id": str(order.employee_id),
        "employee_name": employee_name,
        "program_id": str(order.program_id) if order.program_id else "",
        "required_shifts": order.required_shifts,
        "status": order.status,
    }


async def _save_export(
    session: AsyncSession,
    *,
    org_id: UUID,
    owner_user_id: UUID,
    template_code: str,
    context: dict,
) -> dict:
    file_ref = await FileAccessService().save_rendered_document(
        session,
        template_code=template_code,
        owner_user_id=owner_user_id,
        organization_id=org_id,
        context=context,
    )
    await session.commit()
    return _export_payload(org_id, template_code, file_ref)


@router.post("/orgs/{org_id}/curricula/{program_id}/documents/word")
async def curriculum_program_word(
    org_id: UUID,
    program_id: UUID,
    session: AsyncSession = Depends(get_session),
    ctx: OrgAccessContext = Depends(require_org_access),
    _=Depends(require_module("M06")),
):
    program = await _require_program(
        session, org_id=org_id, program_id=program_id, owner_user_id=ctx.user_id
    )
    return await _save_export(
        session,
        org_id=org_id,
        owner_user_id=ctx.user_id,
        template_code="curricula.program_word",
        context=_program_export_context(org_id, program),
    )


@router.post("/orgs/{org_id}/curricula/{program_id}/documents/excel")
async def curriculum_program_excel(
    org_id: UUID,
    program_id: UUID,
    session: AsyncSession = Depends(get_session),
    ctx: OrgAccessContext = Depends(require_org_access),
    _=Depends(require_module("M06")),
):
    program = await _require_program(
        session, org_id=org_id, program_id=program_id, owner_user_id=ctx.user_id
    )
    return await _save_export(
        session,
        org_id=org_id,
        owner_user_id=ctx.user_id,
        template_code="curricula.program_xlsx",
        context=_program_export_context(org_id, program),
    )


@router.post("/orgs/{org_id}/curricula/internships/{order_id}/documents/word")
async def curriculum_internship_word(
    org_id: UUID,
    order_id: UUID,
    session: AsyncSession = Depends(get_session),
    ctx: OrgAccessContext = Depends(require_org_access),
    _=Depends(require_module("M06")),
):
    order = await _require_internship(
        session, org_id=org_id, order_id=order_id, owner_user_id=ctx.user_id
    )
    context = await _internship_export_context(session, org_id=org_id, order=order)
    return await _save_export(
        session,
        org_id=org_id,
        owner_user_id=ctx.user_id,
        template_code="curricula.internship_word",
        context=context,
    )


@router.post("/orgs/{org_id}/curricula/internships/{order_id}/documents/excel")
async def curriculum_internship_excel(
    org_id: UUID,
    order_id: UUID,
    session: AsyncSession = Depends(get_session),
    ctx: OrgAccessContext = Depends(require_org_access),
    _=Depends(require_module("M06")),
):
    order = await _require_internship(
        session, org_id=org_id, order_id=order_id, owner_user_id=ctx.user_id
    )
    context = await _internship_export_context(session, org_id=org_id, order=order)
    return await _save_export(
        session,
        org_id=org_id,
        owner_user_id=ctx.user_id,
        template_code="curricula.internship_xlsx",
        context=context,
    )
