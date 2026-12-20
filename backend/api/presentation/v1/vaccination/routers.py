from __future__ import annotations

from datetime import date
from uuid import UUID

from fastapi import APIRouter, Depends, Query
from pydantic import BaseModel, Field
from sqlalchemy.ext.asyncio import AsyncSession

from application.vaccination.service import VaccinationService
from domains.ot.infrastructure.persistence.file_access import FileAccessService
from domains.ot.infrastructure.persistence.vaccination_store import SqlAlchemyVaccinationStore
from infrastructure.postgres.session import get_session
from presentation.v1.dependencies.module_access import require_module
from presentation.v1.dependencies.org_access import OrgAccessContext, require_org_access

router = APIRouter(tags=["vaccination"])


class VaccinationPatchBody(BaseModel):
    title: str | None = Field(default=None, max_length=512)
    status: str | None = Field(default=None, max_length=64)
    vaccine_code: str | None = Field(default=None, max_length=64)
    event_date: date | None = None
    record_status: str | None = Field(default=None, max_length=32)
    next_due_date: date | None = None
    dose_number: int | None = Field(default=None, ge=1, le=20)
    schedule_year: int | None = Field(default=None, ge=2000, le=2100)
    employee_id: UUID | None = None
    payload: dict | None = None


class BulkVaccinationEntry(BaseModel):
    employee_id: UUID
    vaccine_code: str = Field(min_length=1, max_length=64)
    event_date: date
    record_status: str = Field(default="done", max_length=32)
    next_due_date: date | None = None
    dose_number: int | None = Field(default=None, ge=1, le=20)


class BulkVaccinationBody(BaseModel):
    visit_title: str = Field(default="Массовая вакцинация", max_length=512)
    schedule_year: int | None = Field(default=None, ge=2000, le=2100)
    entries: list[BulkVaccinationEntry] = Field(min_length=1)


def _service(session: AsyncSession) -> VaccinationService:
    return VaccinationService(SqlAlchemyVaccinationStore(session))


def _export_payload(org_id: UUID, template_code: str, file_ref) -> dict:
    return {
        "template_code": template_code,
        "file_id": str(file_ref.id),
        "size_bytes": file_ref.size_bytes,
        "mime_type": file_ref.mime_type,
        "download_path": f"/api/v1/orgs/{org_id}/files/{file_ref.id}",
    }


@router.patch("/orgs/{org_id}/vaccination/{event_id}")
async def patch_vaccination_event(
    org_id: UUID,
    event_id: UUID,
    body: VaccinationPatchBody,
    session: AsyncSession = Depends(get_session),
    ctx: OrgAccessContext = Depends(require_org_access),
    _=Depends(require_module("M09")),
):
    return await _service(session).patch_event(
        org_id=org_id,
        event_id=event_id,
        owner_user_id=ctx.user_id,
        title=body.title,
        status=body.status,
        vaccine_code=body.vaccine_code,
        event_date=body.event_date,
        record_status=body.record_status,
        next_due_date=body.next_due_date,
        dose_number=body.dose_number,
        schedule_year=body.schedule_year,
        employee_id=body.employee_id,
        payload=body.payload,
    )


@router.get("/orgs/{org_id}/vaccination/calendar")
async def vaccination_calendar(
    org_id: UUID,
    year: int = Query(ge=2000, le=2100),
    session: AsyncSession = Depends(get_session),
    ctx: OrgAccessContext = Depends(require_org_access),
    _=Depends(require_module("M09")),
):
    return await _service(session).calendar(org_id=org_id, owner_user_id=ctx.user_id, year=year)


@router.get("/orgs/{org_id}/vaccination/employees/{employee_id}/card")
async def employee_vaccination_card(
    org_id: UUID,
    employee_id: UUID,
    session: AsyncSession = Depends(get_session),
    ctx: OrgAccessContext = Depends(require_org_access),
    _=Depends(require_module("M09")),
):
    return await _service(session).employee_card(
        org_id=org_id, owner_user_id=ctx.user_id, employee_id=employee_id
    )


@router.get("/orgs/{org_id}/vaccination/overdue")
async def vaccination_overdue(
    org_id: UUID,
    session: AsyncSession = Depends(get_session),
    ctx: OrgAccessContext = Depends(require_org_access),
    _=Depends(require_module("M09")),
):
    return await _service(session).overdue(org_id=org_id, owner_user_id=ctx.user_id)


@router.post("/orgs/{org_id}/vaccination/bulk", status_code=201)
async def bulk_vaccination(
    org_id: UUID,
    body: BulkVaccinationBody,
    session: AsyncSession = Depends(get_session),
    ctx: OrgAccessContext = Depends(require_org_access),
    _=Depends(require_module("M09")),
):
    return await _service(session).bulk_create(
        org_id=org_id,
        owner_user_id=ctx.user_id,
        visit_title=body.visit_title,
        schedule_year=body.schedule_year,
        entries=[e.model_dump() for e in body.entries],
    )


async def _render_event_document(
    *,
    org_id: UUID,
    event_id: UUID,
    session: AsyncSession,
    ctx: OrgAccessContext,
    template_code: str,
) -> dict:
    context = await _service(session).export_context(
        org_id=org_id, event_id=event_id, owner_user_id=ctx.user_id
    )
    file_ref = await FileAccessService().save_rendered_document(
        session,
        template_code=template_code,
        owner_user_id=ctx.user_id,
        organization_id=org_id,
        context=context,
    )
    await session.commit()
    return _export_payload(org_id, template_code, file_ref)


@router.post("/orgs/{org_id}/vaccination/{event_id}/documents/word")
async def vaccination_event_word(
    org_id: UUID,
    event_id: UUID,
    session: AsyncSession = Depends(get_session),
    ctx: OrgAccessContext = Depends(require_org_access),
    _=Depends(require_module("M09")),
):
    return await _render_event_document(
        org_id=org_id,
        event_id=event_id,
        session=session,
        ctx=ctx,
        template_code="vaccination.event_word",
    )


@router.post("/orgs/{org_id}/vaccination/{event_id}/documents/excel")
async def vaccination_event_excel(
    org_id: UUID,
    event_id: UUID,
    session: AsyncSession = Depends(get_session),
    ctx: OrgAccessContext = Depends(require_org_access),
    _=Depends(require_module("M09")),
):
    return await _render_event_document(
        org_id=org_id,
        event_id=event_id,
        session=session,
        ctx=ctx,
        template_code="vaccination.event_xlsx",
    )
