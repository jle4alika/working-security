from __future__ import annotations

from datetime import date
from uuid import UUID

from fastapi import APIRouter, Depends, Query
from pydantic import BaseModel, Field
from sqlalchemy.ext.asyncio import AsyncSession

from application.ppe.service import PpeService
from domain.ppe.ppe_rules import fuzzy_search_etn
from domains.ot.infrastructure.persistence.file_access import FileAccessService
from domains.ot.infrastructure.persistence.ppe_store import SqlAlchemyPpeStore
from infrastructure.postgres.session import get_session
from presentation.v1.dependencies.module_access import require_module
from presentation.v1.dependencies.org_access import OrgAccessContext, require_org_access

router = APIRouter(tags=["ppe"])


class PpePatchBody(BaseModel):
    title: str | None = Field(default=None, max_length=512)
    status: str | None = Field(default=None, max_length=64)
    employee_id: UUID | None = None
    etn_profession_code: str | None = Field(default=None, max_length=64)
    ppe_norm_code: str | None = Field(default=None, max_length=64)
    issue_date: date | None = None
    wear_days: int | None = Field(default=None, ge=0, le=3650)
    size_label: str | None = Field(default=None, max_length=32)
    payload: dict | None = None


class PpeFromRiskBody(BaseModel):
    employee_id: UUID
    issue_date: date | None = None
    wear_days: int = Field(default=365, ge=1, le=3650)
    size_label: str = Field(default="", max_length=32)
    ppe_norm_code: str | None = Field(default=None, max_length=64)


def _service(session: AsyncSession) -> PpeService:
    return PpeService(SqlAlchemyPpeStore(session))


def _export_payload(org_id: UUID, template_code: str, file_ref) -> dict:
    return {
        "template_code": template_code,
        "file_id": str(file_ref.id),
        "size_bytes": file_ref.size_bytes,
        "mime_type": file_ref.mime_type,
        "download_path": f"/api/v1/orgs/{org_id}/files/{file_ref.id}",
    }


@router.patch("/orgs/{org_id}/ppe/{issue_id}")
async def patch_ppe_issue(
    org_id: UUID,
    issue_id: UUID,
    body: PpePatchBody,
    session: AsyncSession = Depends(get_session),
    ctx: OrgAccessContext = Depends(require_org_access),
    _=Depends(require_module("M12")),
):
    return await _service(session).patch_issue(
        org_id=org_id,
        issue_id=issue_id,
        owner_user_id=ctx.user_id,
        title=body.title,
        status=body.status,
        employee_id=body.employee_id,
        etn_profession_code=body.etn_profession_code,
        ppe_norm_code=body.ppe_norm_code,
        issue_date=body.issue_date,
        wear_days=body.wear_days,
        size_label=body.size_label,
        payload=body.payload,
    )


@router.get("/orgs/{org_id}/ppe/etn/search")
async def search_etn(
    org_id: UUID,
    q: str = Query(default="", max_length=128),
    ctx: OrgAccessContext = Depends(require_org_access),
    _=Depends(require_module("M12")),
):
    _ = org_id
    return {"items": fuzzy_search_etn(q)}


@router.get("/orgs/{org_id}/ppe/overdue-replacements")
async def overdue_replacements(
    org_id: UUID,
    session: AsyncSession = Depends(get_session),
    ctx: OrgAccessContext = Depends(require_org_access),
    _=Depends(require_module("M12")),
):
    return await _service(session).overdue_replacements(org_id=org_id, owner_user_id=ctx.user_id)


@router.post("/orgs/{org_id}/ppe/from-risk/{risk_card_id}", status_code=201)
async def create_ppe_from_risk(
    org_id: UUID,
    risk_card_id: UUID,
    body: PpeFromRiskBody,
    session: AsyncSession = Depends(get_session),
    ctx: OrgAccessContext = Depends(require_org_access),
    _=Depends(require_module("M12")),
):
    return await _service(session).create_from_risk(
        org_id=org_id,
        owner_user_id=ctx.user_id,
        risk_card_id=risk_card_id,
        employee_id=body.employee_id,
        issue_date=body.issue_date,
        wear_days=body.wear_days,
        size_label=body.size_label,
        ppe_norm_code=body.ppe_norm_code,
    )


async def _render_issue_document(
    *,
    org_id: UUID,
    issue_id: UUID,
    session: AsyncSession,
    ctx: OrgAccessContext,
    template_code: str,
) -> dict:
    context = await _service(session).export_context(
        org_id=org_id, issue_id=issue_id, owner_user_id=ctx.user_id
    )
    file_access = FileAccessService()
    file_ref = await file_access.save_rendered_document(
        session,
        template_code=template_code,
        owner_user_id=ctx.user_id,
        organization_id=org_id,
        context=context,
    )
    await session.commit()
    return _export_payload(org_id, template_code, file_ref)


@router.post("/orgs/{org_id}/ppe/{issue_id}/documents/word")
async def ppe_issue_word(
    org_id: UUID,
    issue_id: UUID,
    session: AsyncSession = Depends(get_session),
    ctx: OrgAccessContext = Depends(require_org_access),
    _=Depends(require_module("M12")),
):
    return await _render_issue_document(
        org_id=org_id,
        issue_id=issue_id,
        session=session,
        ctx=ctx,
        template_code="ppe.issue_word",
    )


@router.post("/orgs/{org_id}/ppe/{issue_id}/documents/excel")
async def ppe_issue_excel(
    org_id: UUID,
    issue_id: UUID,
    session: AsyncSession = Depends(get_session),
    ctx: OrgAccessContext = Depends(require_org_access),
    _=Depends(require_module("M12")),
):
    return await _render_issue_document(
        org_id=org_id,
        issue_id=issue_id,
        session=session,
        ctx=ctx,
        template_code="ppe.issue_xlsx",
    )
