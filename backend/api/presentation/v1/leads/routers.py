from __future__ import annotations

from fastapi import APIRouter, Depends
from pydantic import BaseModel, EmailStr, Field
from sqlalchemy.ext.asyncio import AsyncSession

from domains.ot.infrastructure.models import ConnectionRequestModel, SpecialTariffApplicationModel
from infrastructure.captcha.verify import require_valid_captcha
from infrastructure.postgres.session import get_session
from infrastructure.smtp.lead_notify import notify_operator_about_lead
from infrastructure.smtp.repository import AbstractSmtpRepository, get_smtp_repository

router = APIRouter(prefix="/public/leads", tags=["leads"])


class ConnectionLeadBody(BaseModel):
    contact_email: EmailStr
    tariff_preset: str | None = None
    organization_name: str = ""
    comment: str = ""
    contact_phone: str = ""
    contact_method: str = ""
    convenient_time: str = ""
    org_count: int | None = None
    policy_ack: bool = False
    captcha_token: str = Field(default="")


class SpecialTariffLeadBody(BaseModel):
    contact_email: EmailStr
    contact_phone: str = ""
    basis_type: str = Field(min_length=1, max_length=64)
    basis_reference: str = Field(default="", max_length=255)
    comment: str = ""
    policy_ack: bool = False
    captcha_token: str = Field(default="")


@router.post("/connection", status_code=201)
async def connection_lead(
    body: ConnectionLeadBody,
    session: AsyncSession = Depends(get_session),
    smtp: AbstractSmtpRepository = Depends(get_smtp_repository),
):
    require_valid_captcha(body.captcha_token)
    if not body.policy_ack:
        from common.exceptions.errors import AppError

        raise AppError("Требуется подтверждение политики")
    row = ConnectionRequestModel(
        lead_kind="connection",
        contact_email=body.contact_email,
        contact_phone=body.contact_phone,
        tariff_preset=body.tariff_preset,
        payload={
            "organization_name": body.organization_name,
            "comment": body.comment,
            "contact_method": body.contact_method,
            "convenient_time": body.convenient_time,
            "org_count": body.org_count,
            "validation_schema_version": 1,
        },
    )
    session.add(row)
    await session.commit()
    await notify_operator_about_lead(
        smtp,
        kind="connection",
        lead_id=str(row.id),
        contact_email=str(body.contact_email),
        details=f"Организация: {body.organization_name or '—'}",
    )
    return {"id": str(row.id), "status": row.status, "kind": row.lead_kind}


@router.post("/special-tariff", status_code=201)
async def special_tariff_lead(
    body: SpecialTariffLeadBody,
    session: AsyncSession = Depends(get_session),
    smtp: AbstractSmtpRepository = Depends(get_smtp_repository),
):
    require_valid_captcha(body.captcha_token)
    if not body.policy_ack:
        from common.exceptions.errors import AppError

        raise AppError("Требуется подтверждение политики")
    row = SpecialTariffApplicationModel(
        contact_email=body.contact_email,
        contact_phone=body.contact_phone,
        basis_type=body.basis_type,
        basis_reference=body.basis_reference,
        payload={"comment": body.comment, "validation_schema_version": 1},
    )
    session.add(row)
    await session.commit()
    await notify_operator_about_lead(
        smtp,
        kind="special-tariff",
        lead_id=str(row.id),
        contact_email=str(body.contact_email),
        details=f"Основание: {body.basis_type}",
    )
    return {"id": str(row.id), "status": row.status}
