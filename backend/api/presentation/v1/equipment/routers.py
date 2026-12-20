"""М21 — оборудование, QR-бирки, осмотры."""

from __future__ import annotations

import secrets
from datetime import UTC, datetime, timedelta
from uuid import UUID

from fastapi import APIRouter, Depends
from pydantic import BaseModel, Field
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from common.exceptions.errors import NotFoundError
from domains.ot.infrastructure.models import EquipmentUnitModel, PublicShareTokenModel
from domains.ot.infrastructure.persistence.file_access import FileAccessService
from presentation.v1.dependencies.module_access import require_module
from presentation.v1.dependencies.org_access import OrgAccessContext, require_org_access
from infrastructure.postgres.session import get_session

router = APIRouter(tags=["equipment"])


class InspectionBody(BaseModel):
    operation: str = Field(default="routine", max_length=64)
    result: str = Field(default="ok", max_length=32)
    performed_at: str | None = None
    comment: str = ""


@router.post("/orgs/{org_id}/equipment/{unit_id}/qr", status_code=201)
async def equipment_qr_label(
    org_id: UUID,
    unit_id: UUID,
    session: AsyncSession = Depends(get_session),
    ctx: OrgAccessContext = Depends(require_org_access),
    __=Depends(require_module("M21")),
):
    r = await session.execute(
        select(EquipmentUnitModel).where(
            EquipmentUnitModel.id == unit_id,
            EquipmentUnitModel.organization_id == org_id,
            EquipmentUnitModel.owner_user_id == ctx.user_id,
        )
    )
    unit = r.scalar_one_or_none()
    if not unit:
        raise NotFoundError("Единица оборудования не найдена")
    token = secrets.token_urlsafe(20)
    session.add(
        PublicShareTokenModel(
            token=token,
            resource_type="equipment_unit",
            resource_id=unit_id,
        )
    )
    payload = dict(unit.payload or {})
    payload["qr_token"] = token
    unit.payload = payload
    await session.commit()
    return {
        "token": token,
        "resolve_path": f"/api/v1/public/equipment/{token}",
        "unit_title": unit.title,
    }


@router.get("/public/equipment/{token}")
async def public_equipment_resolve(token: str, session: AsyncSession = Depends(get_session)):
    r = await session.execute(
        select(PublicShareTokenModel).where(
            PublicShareTokenModel.token == token,
            PublicShareTokenModel.resource_type == "equipment_unit",
        )
    )
    tok = r.scalar_one_or_none()
    if not tok:
        raise NotFoundError("Бирка не найдена")
    r2 = await session.execute(
        select(EquipmentUnitModel).where(EquipmentUnitModel.id == tok.resource_id)
    )
    unit = r2.scalar_one_or_none()
    if not unit:
        raise NotFoundError("Оборудование не найдено")
    public_payload = {
        "title": unit.title,
        "status": unit.status,
        "inventory_number": (unit.payload or {}).get("inventory_number"),
        "next_inspection_due": (unit.payload or {}).get("next_inspection_due"),
    }
    return {"unit_id": str(unit.id), "public": public_payload}


@router.post("/orgs/{org_id}/equipment/{unit_id}/inspections", status_code=201)
async def record_inspection(
    org_id: UUID,
    unit_id: UUID,
    body: InspectionBody,
    session: AsyncSession = Depends(get_session),
    ctx: OrgAccessContext = Depends(require_org_access),
    __=Depends(require_module("M21")),
):
    r = await session.execute(
        select(EquipmentUnitModel).where(
            EquipmentUnitModel.id == unit_id,
            EquipmentUnitModel.organization_id == org_id,
            EquipmentUnitModel.owner_user_id == ctx.user_id,
        )
    )
    unit = r.scalar_one_or_none()
    if not unit:
        raise NotFoundError("Единица оборудования не найдена")
    performed = body.performed_at or datetime.now(UTC).replace(tzinfo=None).isoformat() + "Z"
    payload = dict(unit.payload or {})
    inspections = list(payload.get("inspections") or [])
    inspections.append(
        {
            "operation": body.operation,
            "result": body.result,
            "performed_at": performed,
            "comment": body.comment,
        }
    )
    payload["inspections"] = inspections[-100:]
    payload["last_inspection_at"] = performed
    period_days = int(payload.get("inspection_period_days") or 365)
    due = datetime.now(UTC).replace(tzinfo=None) + timedelta(days=period_days)
    payload["next_inspection_due"] = due.date().isoformat()
    unit.payload = payload
    await session.commit()
    return {
        "unit_id": str(unit.id),
        "inspection_count": len(inspections),
        "next_inspection_due": payload["next_inspection_due"],
    }


async def _require_unit(
    session: AsyncSession,
    *,
    org_id: UUID,
    unit_id: UUID,
    owner_user_id,
) -> EquipmentUnitModel:
    r = await session.execute(
        select(EquipmentUnitModel).where(
            EquipmentUnitModel.id == unit_id,
            EquipmentUnitModel.organization_id == org_id,
            EquipmentUnitModel.owner_user_id == owner_user_id,
        )
    )
    unit = r.scalar_one_or_none()
    if not unit:
        raise NotFoundError("Единица оборудования не найдена")
    return unit


def _export_payload(org_id: UUID, template_code: str, file_ref) -> dict:
    return {
        "template_code": template_code,
        "file_id": str(file_ref.id),
        "size_bytes": file_ref.size_bytes,
        "mime_type": file_ref.mime_type,
        "download_path": f"/api/v1/orgs/{org_id}/files/{file_ref.id}",
    }


@router.post("/orgs/{org_id}/equipment/{unit_id}/documents/word")
async def equipment_unit_word(
    org_id: UUID,
    unit_id: UUID,
    session: AsyncSession = Depends(get_session),
    ctx: OrgAccessContext = Depends(require_org_access),
    __=Depends(require_module("M21")),
):
    unit = await _require_unit(session, org_id=org_id, unit_id=unit_id, owner_user_id=ctx.user_id)
    template_code = "equipment.unit_word"
    payload = unit.payload or {}
    context = {
        "title": f"Оборудование: {unit.title}",
        "organization_id": str(org_id),
        "resource_id": str(unit.id),
        "resource_title": unit.title,
        "status": unit.status,
        "detail": f"Инв. № {payload.get('inventory_number', '—')}",
    }
    file_ref = await FileAccessService().save_rendered_document(
        session,
        template_code=template_code,
        owner_user_id=ctx.user_id,
        organization_id=org_id,
        context=context,
    )
    await session.commit()
    return _export_payload(org_id, template_code, file_ref)


@router.post("/orgs/{org_id}/equipment/{unit_id}/documents/excel")
async def equipment_unit_excel(
    org_id: UUID,
    unit_id: UUID,
    session: AsyncSession = Depends(get_session),
    ctx: OrgAccessContext = Depends(require_org_access),
    __=Depends(require_module("M21")),
):
    unit = await _require_unit(session, org_id=org_id, unit_id=unit_id, owner_user_id=ctx.user_id)
    template_code = "equipment.unit_xlsx"
    context = {
        "title": f"Оборудование: {unit.title}",
        "organization_id": str(org_id),
        "resource_id": str(unit.id),
        "resource_title": unit.title,
        "status": unit.status,
        "detail": "Краткая выгрузка паспорта/осмотров",
    }
    file_ref = await FileAccessService().save_rendered_document(
        session,
        template_code=template_code,
        owner_user_id=ctx.user_id,
        organization_id=org_id,
        context=context,
    )
    await session.commit()
    return _export_payload(org_id, template_code, file_ref)
