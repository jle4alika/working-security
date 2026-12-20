from __future__ import annotations

from uuid import UUID

from fastapi import APIRouter, Depends
from pydantic import BaseModel, Field
from sqlalchemy.ext.asyncio import AsyncSession

from application.medical.service import MedicalService
from domains.ot.infrastructure.persistence.file_access import FileAccessService
from domains.ot.infrastructure.persistence.medical_store import SqlAlchemyMedicalStore
from infrastructure.postgres.session import get_session
from presentation.v1.dependencies.module_access import require_module
from presentation.v1.dependencies.org_access import OrgAccessContext, require_org_access

router = APIRouter(tags=["medical"])


class CampaignPatchBody(BaseModel):
    title: str | None = Field(default=None, max_length=512)
    status: str | None = Field(default=None, max_length=64)
    campaign_year: int | None = Field(default=None, ge=2000, le=2100)
    campaign_kind: str | None = Field(default=None, max_length=64)
    workflow_status: str | None = Field(default=None, max_length=32)
    payload: dict | None = None


def _service(session: AsyncSession) -> MedicalService:
    return MedicalService(SqlAlchemyMedicalStore(session))


def _export_payload(org_id: UUID, template_code: str, file_ref) -> dict:
    return {
        "template_code": template_code,
        "file_id": str(file_ref.id),
        "size_bytes": file_ref.size_bytes,
        "mime_type": file_ref.mime_type,
        "download_path": f"/api/v1/orgs/{org_id}/files/{file_ref.id}",
    }


@router.patch("/orgs/{org_id}/medical/{campaign_id}")
async def patch_campaign(
    org_id: UUID,
    campaign_id: UUID,
    body: CampaignPatchBody,
    session: AsyncSession = Depends(get_session),
    ctx: OrgAccessContext = Depends(require_org_access),
    _=Depends(require_module("M08")),
):
    return await _service(session).patch_campaign(
        org_id=org_id,
        campaign_id=campaign_id,
        owner_user_id=ctx.user_id,
        title=body.title,
        status=body.status,
        campaign_year=body.campaign_year,
        campaign_kind=body.campaign_kind,
        workflow_status=body.workflow_status,
        payload=body.payload,
    )


@router.post("/orgs/{org_id}/medical/{campaign_id}/activate")
async def activate_campaign(
    org_id: UUID,
    campaign_id: UUID,
    session: AsyncSession = Depends(get_session),
    ctx: OrgAccessContext = Depends(require_org_access),
    _=Depends(require_module("M08")),
):
    return await _service(session).activate(
        org_id=org_id, campaign_id=campaign_id, owner_user_id=ctx.user_id
    )


@router.post("/orgs/{org_id}/medical/{campaign_id}/close")
async def close_campaign(
    org_id: UUID,
    campaign_id: UUID,
    session: AsyncSession = Depends(get_session),
    ctx: OrgAccessContext = Depends(require_org_access),
    _=Depends(require_module("M08")),
):
    return await _service(session).close(
        org_id=org_id, campaign_id=campaign_id, owner_user_id=ctx.user_id
    )


@router.get("/orgs/{org_id}/medical/{campaign_id}/eligible-employees")
async def eligible_employees_preview(
    org_id: UUID,
    campaign_id: UUID,
    session: AsyncSession = Depends(get_session),
    ctx: OrgAccessContext = Depends(require_org_access),
    _=Depends(require_module("M08")),
):
    return await _service(session).eligible_employees_preview(
        org_id=org_id, campaign_id=campaign_id, owner_user_id=ctx.user_id
    )


@router.post("/orgs/{org_id}/medical/{campaign_id}/documents/word")
async def medical_campaign_word(
    org_id: UUID,
    campaign_id: UUID,
    session: AsyncSession = Depends(get_session),
    ctx: OrgAccessContext = Depends(require_org_access),
    _=Depends(require_module("M08")),
):
    context = await _service(session).export_context(
        org_id=org_id, campaign_id=campaign_id, owner_user_id=ctx.user_id
    )
    template_code = "medical.campaign_word"
    file_ref = await FileAccessService().save_rendered_document(
        session,
        template_code=template_code,
        owner_user_id=ctx.user_id,
        organization_id=org_id,
        context=context,
    )
    await session.commit()
    return _export_payload(org_id, template_code, file_ref)


@router.post("/orgs/{org_id}/medical/{campaign_id}/documents/excel")
async def medical_campaign_excel(
    org_id: UUID,
    campaign_id: UUID,
    session: AsyncSession = Depends(get_session),
    ctx: OrgAccessContext = Depends(require_org_access),
    _=Depends(require_module("M08")),
):
    context = await _service(session).export_context(
        org_id=org_id, campaign_id=campaign_id, owner_user_id=ctx.user_id
    )
    template_code = "medical.campaign_xlsx"
    file_ref = await FileAccessService().save_rendered_document(
        session,
        template_code=template_code,
        owner_user_id=ctx.user_id,
        organization_id=org_id,
        context=context,
    )
    await session.commit()
    return _export_payload(org_id, template_code, file_ref)
