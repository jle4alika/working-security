from __future__ import annotations

from uuid import UUID

from fastapi import APIRouter, Depends
from pydantic import BaseModel, Field
from sqlalchemy.ext.asyncio import AsyncSession

from application.risk_assessment.service import RiskAssessmentService
from domains.ot.infrastructure.persistence.file_access import FileAccessService
from domains.ot.infrastructure.persistence.risk_assessment_store import (
    SqlAlchemyRiskAssessmentStore,
)
from infrastructure.postgres.session import get_session
from presentation.v1.dependencies.module_access import require_module
from presentation.v1.dependencies.org_access import OrgAccessContext, require_org_access

router = APIRouter(tags=["risk_assessment"])


class RiskCardPatchBody(BaseModel):
    title: str | None = Field(default=None, max_length=512)
    status: str | None = Field(default=None, max_length=64)
    position_title: str | None = Field(default=None, max_length=255)
    hazard_code: str | None = Field(default=None, max_length=64)
    severity: int | None = Field(default=None, ge=1, le=5)
    probability: int | None = Field(default=None, ge=1, le=5)
    residual_severity: int | None = Field(default=None, ge=1, le=5)
    residual_probability: int | None = Field(default=None, ge=1, le=5)
    control_measures: list | None = None
    payload: dict | None = None


def _service(session: AsyncSession) -> RiskAssessmentService:
    return RiskAssessmentService(SqlAlchemyRiskAssessmentStore(session))


def _export_payload(org_id: UUID, template_code: str, file_ref) -> dict:
    return {
        "template_code": template_code,
        "file_id": str(file_ref.id),
        "size_bytes": file_ref.size_bytes,
        "mime_type": file_ref.mime_type,
        "download_path": f"/api/v1/orgs/{org_id}/files/{file_ref.id}",
    }


@router.patch("/orgs/{org_id}/risk_assessment/{card_id}")
async def patch_risk_card(
    org_id: UUID,
    card_id: UUID,
    body: RiskCardPatchBody,
    session: AsyncSession = Depends(get_session),
    ctx: OrgAccessContext = Depends(require_org_access),
    _=Depends(require_module("M10")),
):
    return await _service(session).patch_card(
        org_id=org_id,
        card_id=card_id,
        owner_user_id=ctx.user_id,
        title=body.title,
        status=body.status,
        position_title=body.position_title,
        hazard_code=body.hazard_code,
        severity=body.severity,
        probability=body.probability,
        residual_severity=body.residual_severity,
        residual_probability=body.residual_probability,
        control_measures=body.control_measures,
        payload=body.payload,
    )


@router.get("/orgs/{org_id}/risk_assessment/{card_id}/score")
async def get_risk_score(
    org_id: UUID,
    card_id: UUID,
    session: AsyncSession = Depends(get_session),
    ctx: OrgAccessContext = Depends(require_org_access),
    _=Depends(require_module("M10")),
):
    return await _service(session).score_view(
        org_id=org_id, card_id=card_id, owner_user_id=ctx.user_id
    )


@router.post("/orgs/{org_id}/risk_assessment/{card_id}/documents/word")
async def risk_card_word(
    org_id: UUID,
    card_id: UUID,
    session: AsyncSession = Depends(get_session),
    ctx: OrgAccessContext = Depends(require_org_access),
    _=Depends(require_module("M10")),
):
    template_code = "risk_assessment.card_word"
    context = await _service(session).export_context(
        org_id=org_id, card_id=card_id, owner_user_id=ctx.user_id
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


@router.post("/orgs/{org_id}/risk_assessment/{card_id}/documents/excel")
async def risk_card_excel(
    org_id: UUID,
    card_id: UUID,
    session: AsyncSession = Depends(get_session),
    ctx: OrgAccessContext = Depends(require_org_access),
    _=Depends(require_module("M10")),
):
    template_code = "risk_assessment.card_xlsx"
    context = await _service(session).export_context(
        org_id=org_id, card_id=card_id, owner_user_id=ctx.user_id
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
