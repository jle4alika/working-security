from __future__ import annotations

import secrets
import uuid
from uuid import UUID

from typing import Any

from fastapi import APIRouter, Depends, File, Form, Query, UploadFile
from pydantic import BaseModel, Field
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from common.exceptions.errors import AppError, NotFoundError
from core.config import settings
from presentation.v1.audit.checklist_present import edition_snapshot
from domains.ot.infrastructure.persistence.audit_offline_sync import sync_audit_batch
from domains.ot.infrastructure.persistence.audit_public_share import (
    load_public_audit_report,
    new_share_expires_at,
    share_token_is_active,
    utc_now_naive,
)
from domains.ot.infrastructure.persistence.file_access import FileAccessService
from domains.ot.infrastructure.models import (
    AuditChecklistItemModel,
    AuditInspectionModel,
    ReferenceEditionModel,
    AuditItemResultModel,
    FileObjectModel,
    PublicShareTokenModel,
    ViolationRemediationPlanModel,
)
from infrastructure.celery_workers.tasks.files import compress_image
from infrastructure.document_generation.task_enqueue import enqueue_render_document
from infrastructure.files.local_storage import LocalFileStorage
from infrastructure.postgres.session import get_session
from presentation.v1.dependencies.module_access import require_module
from presentation.v1.dependencies.org_access import OrgAccessContext, require_org_access

router = APIRouter(tags=["audit"])


class SyncBody(BaseModel):
    items: list[dict] = Field(default_factory=list)


class ItemResultBody(BaseModel):
    checklist_item_id: UUID | None = None
    answer: str = ""
    legal_basis: str = ""
    penalties: dict[str, Any] = Field(default_factory=dict)
    photo_file_ids: list[str] = Field(default_factory=list)
    client_id: str | None = None


class ItemResultPatchBody(BaseModel):
    checklist_item_id: UUID | None = None
    answer: str | None = None
    legal_basis: str | None = None
    penalties: dict[str, Any] | None = None
    photo_file_ids: list[str] | None = None


def _enqueue_compress(file_id: uuid.UUID) -> None:
    try:
        compress_image.delay(str(file_id))
    except Exception:
        # TODO: лог при недоступном брокере Celery
        pass


def _penalties_from_payload_and_items(
    payload: dict,
    item_rows: list[AuditItemResultModel],
) -> dict:
    if payload.get("penalties"):
        return payload["penalties"]
    totals = {"dl": 0, "ip": 0, "ul": 0}
    for row in item_rows:
        for key in totals:
            value = (row.penalties or {}).get(key)
            if isinstance(value, (int, float)):
                totals[key] += int(value)
    return totals


def _item_result_json(row: AuditItemResultModel, *, checklist_text: str | None = None) -> dict:
    return {
        "id": str(row.id),
        "checklist_item_id": str(row.checklist_item_id) if row.checklist_item_id else None,
        "checklist_text": checklist_text,
        "client_id": row.client_id,
        "answer": row.answer,
        "legal_basis": row.legal_basis,
        "penalties": row.penalties,
        "photo_file_ids": row.photo_file_ids or [],
        "updated_at": row.updated_at.isoformat() if row.updated_at else None,
    }


def _checklist_json(
    row: AuditChecklistItemModel,
    *,
    edition: dict[str, Any] | None = None,
) -> dict[str, Any]:
    return {
        "id": str(row.id),
        "text": row.text,
        "edition_id": str(row.edition_id) if row.edition_id else None,
        "edition": edition,
        "industry_block": row.industry_block,
        "penalties": row.penalties,
    }


async def _require_audit(
    session: AsyncSession,
    *,
    org_id: UUID,
    audit_id: UUID,
    owner_user_id: UUID,
) -> AuditInspectionModel:
    r = await session.execute(
        select(AuditInspectionModel).where(
            AuditInspectionModel.id == audit_id,
            AuditInspectionModel.organization_id == org_id,
            AuditInspectionModel.owner_user_id == owner_user_id,
        )
    )
    audit = r.scalar_one_or_none()
    if not audit:
        raise NotFoundError("Проверка не найдена")
    return audit


async def _checklist_text_map(
    session: AsyncSession,
    checklist_ids: set[UUID],
) -> dict[UUID, str]:
    if not checklist_ids:
        return {}
    r = await session.execute(
        select(AuditChecklistItemModel).where(AuditChecklistItemModel.id.in_(checklist_ids))
    )
    return {row.id: row.text for row in r.scalars().all()}


def _items_for_report(
    payload: dict,
    item_rows: list[AuditItemResultModel],
    checklist_texts: dict[UUID, str],
) -> list[dict]:
    if payload.get("items"):
        return payload["items"]
    items: list[dict] = []
    for row in item_rows:
        text = checklist_texts.get(row.checklist_item_id) if row.checklist_item_id else None
        items.append(
            {
                "text": text or "",
                "answer": row.answer,
                "legal_basis": row.legal_basis,
                "penalties": row.penalties,
                "checklist_item_id": str(row.checklist_item_id) if row.checklist_item_id else None,
            }
        )
    return items


async def _audit_report_context(
    session: AsyncSession,
    org_id: UUID,
    audit: AuditInspectionModel,
) -> dict:
    r_items = await session.execute(
        select(AuditItemResultModel).where(AuditItemResultModel.inspection_id == audit.id)
    )
    item_rows = list(r_items.scalars().all())
    checklist_ids = {row.checklist_item_id for row in item_rows if row.checklist_item_id}
    checklist_texts = await _checklist_text_map(session, checklist_ids)
    payload = audit.payload or {}
    r_plan = await session.execute(
        select(ViolationRemediationPlanModel).where(
            ViolationRemediationPlanModel.inspection_id == audit.id
        )
    )
    plan = r_plan.scalar_one_or_none()
    return {
        "title": audit.title,
        "organization_id": str(org_id),
        "inspection_date": payload.get("inspection_date") or payload.get("date"),
        "status": audit.status,
        "payload": payload,
        "penalties": _penalties_from_payload_and_items(payload, item_rows),
        "items": _items_for_report(payload, item_rows, checklist_texts),
        "remediation_plan": (plan.payload if plan else None) or payload.get("remediation_plan"),
    }


@router.get("/orgs/{org_id}/audits/checklist")
async def audit_checklist_for_specialist(
    org_id: UUID,
    edition_id: UUID | None = None,
    industry_block: str | None = None,
    session: AsyncSession = Depends(get_session),
    ctx: OrgAccessContext = Depends(require_org_access),
    _=Depends(require_module("M01")),
):
    _ = org_id, ctx
    stmt = select(AuditChecklistItemModel)
    if edition_id is not None:
        stmt = stmt.where(AuditChecklistItemModel.edition_id == edition_id)
    if industry_block is not None:
        stmt = stmt.where(AuditChecklistItemModel.industry_block == industry_block)
    rows = (await session.execute(stmt)).scalars().all()
    edition_ids = {row.edition_id for row in rows if row.edition_id}
    editions: dict[UUID, ReferenceEditionModel] = {}
    if edition_ids:
        er = await session.execute(
            select(ReferenceEditionModel).where(ReferenceEditionModel.id.in_(edition_ids))
        )
        editions = {e.id: e for e in er.scalars().all()}
    return [
        _checklist_json(
            x,
            edition=edition_snapshot(editions[x.edition_id]) if x.edition_id in editions else None,
        )
        for x in rows
    ]


@router.get("/orgs/{org_id}/audits/{audit_id}/items")
async def list_audit_item_results(
    org_id: UUID,
    audit_id: UUID,
    session: AsyncSession = Depends(get_session),
    ctx: OrgAccessContext = Depends(require_org_access),
    _=Depends(require_module("M01")),
):
    await _require_audit(session, org_id=org_id, audit_id=audit_id, owner_user_id=ctx.user_id)
    r = await session.execute(
        select(AuditItemResultModel).where(AuditItemResultModel.inspection_id == audit_id)
    )
    rows = list(r.scalars().all())
    checklist_ids = {row.checklist_item_id for row in rows if row.checklist_item_id}
    texts = await _checklist_text_map(session, checklist_ids)
    return [
        _item_result_json(
            row,
            checklist_text=texts.get(row.checklist_item_id) if row.checklist_item_id else None,
        )
        for row in rows
    ]


@router.post("/orgs/{org_id}/audits/{audit_id}/items", status_code=201)
async def create_audit_item_result(
    org_id: UUID,
    audit_id: UUID,
    body: ItemResultBody,
    session: AsyncSession = Depends(get_session),
    ctx: OrgAccessContext = Depends(require_org_access),
    _=Depends(require_module("M01")),
):
    await _require_audit(session, org_id=org_id, audit_id=audit_id, owner_user_id=ctx.user_id)
    row = AuditItemResultModel(
        inspection_id=audit_id,
        checklist_item_id=body.checklist_item_id,
        answer=body.answer,
        legal_basis=body.legal_basis,
        penalties=body.penalties,
        photo_file_ids=body.photo_file_ids,
        client_id=body.client_id,
    )
    session.add(row)
    await session.commit()
    await session.refresh(row)
    text = None
    if row.checklist_item_id:
        texts = await _checklist_text_map(session, {row.checklist_item_id})
        text = texts.get(row.checklist_item_id)
    return _item_result_json(row, checklist_text=text)


@router.patch("/orgs/{org_id}/audits/{audit_id}/items/{item_id}")
async def patch_audit_item_result(
    org_id: UUID,
    audit_id: UUID,
    item_id: UUID,
    body: ItemResultPatchBody,
    session: AsyncSession = Depends(get_session),
    ctx: OrgAccessContext = Depends(require_org_access),
    _=Depends(require_module("M01")),
):
    await _require_audit(session, org_id=org_id, audit_id=audit_id, owner_user_id=ctx.user_id)
    r = await session.execute(
        select(AuditItemResultModel).where(
            AuditItemResultModel.id == item_id,
            AuditItemResultModel.inspection_id == audit_id,
        )
    )
    row = r.scalar_one_or_none()
    if not row:
        raise NotFoundError("Пункт проверки не найден")
    if body.checklist_item_id is not None:
        row.checklist_item_id = body.checklist_item_id
    if body.answer is not None:
        row.answer = body.answer
    if body.legal_basis is not None:
        row.legal_basis = body.legal_basis
    if body.penalties is not None:
        row.penalties = body.penalties
    if body.photo_file_ids is not None:
        row.photo_file_ids = body.photo_file_ids
    await session.commit()
    await session.refresh(row)
    text = None
    if row.checklist_item_id:
        texts = await _checklist_text_map(session, {row.checklist_item_id})
        text = texts.get(row.checklist_item_id)
    return _item_result_json(row, checklist_text=text)


class RemediationPlanBody(BaseModel):
    status: str = "draft"
    payload: dict[str, Any] = Field(default_factory=dict)


@router.get("/orgs/{org_id}/audits/{audit_id}/remediation-plan")
async def get_remediation_plan(
    org_id: UUID,
    audit_id: UUID,
    session: AsyncSession = Depends(get_session),
    ctx: OrgAccessContext = Depends(require_org_access),
    _=Depends(require_module("M01")),
):
    await _require_audit(session, org_id=org_id, audit_id=audit_id, owner_user_id=ctx.user_id)
    r = await session.execute(
        select(ViolationRemediationPlanModel).where(
            ViolationRemediationPlanModel.inspection_id == audit_id
        )
    )
    plan = r.scalar_one_or_none()
    if not plan:
        return {"status": "draft", "payload": {}}
    return {"status": plan.status, "payload": plan.payload}


@router.put("/orgs/{org_id}/audits/{audit_id}/remediation-plan")
async def put_remediation_plan(
    org_id: UUID,
    audit_id: UUID,
    body: RemediationPlanBody,
    session: AsyncSession = Depends(get_session),
    ctx: OrgAccessContext = Depends(require_org_access),
    _=Depends(require_module("M01")),
):
    await _require_audit(session, org_id=org_id, audit_id=audit_id, owner_user_id=ctx.user_id)
    r = await session.execute(
        select(ViolationRemediationPlanModel).where(
            ViolationRemediationPlanModel.inspection_id == audit_id
        )
    )
    plan = r.scalar_one_or_none()
    if not plan:
        plan = ViolationRemediationPlanModel(inspection_id=audit_id)
        session.add(plan)
    plan.status = body.status
    plan.payload = body.payload
    await session.commit()
    await session.refresh(plan)
    return {"status": plan.status, "payload": plan.payload}


@router.post("/orgs/{org_id}/audits/sync")
async def audit_sync(
    org_id: UUID,
    body: SyncBody,
    session: AsyncSession = Depends(get_session),
    ctx=Depends(require_org_access),
    _=Depends(require_module("M01")),
):
    result = await sync_audit_batch(
        session,
        organization_id=org_id,
        owner_user_id=ctx.user_id,
        items=body.items,
    )
    await session.commit()
    return result


@router.post("/orgs/{org_id}/audits/{audit_id}/photos", status_code=201)
async def audit_photo_upload(
    org_id: UUID,
    audit_id: UUID,
    file: UploadFile = File(...),
    item_result_id: UUID | None = Form(default=None),
    session: AsyncSession = Depends(get_session),
    ctx: OrgAccessContext = Depends(require_org_access),
    _=Depends(require_module("M01")),
):
    await _require_audit(session, org_id=org_id, audit_id=audit_id, owner_user_id=ctx.user_id)

    data = await file.read()
    if len(data) > settings.AUDIT_MAX_PHOTO_BYTES:
        raise AppError("Файл превышает допустимый размер")
    allowed_mimes = {
        "image/jpeg",
        "image/png",
        "image/webp",
        "image/heic",
        "image/heif",
    }
    mime = file.content_type or "application/octet-stream"
    if mime not in allowed_mimes and not mime.startswith("image/"):
        raise AppError("Допустимы только изображения")
    storage = LocalFileStorage()
    suffix = ".jpg"
    if file.filename and "." in file.filename:
        suffix = "." + file.filename.rsplit(".", 1)[-1].lower()
    storage_key = storage.save_bytes(data, suffix=suffix)
    file_row = FileObjectModel(
        organization_id=org_id,
        owner_user_id=ctx.user_id,
        storage_key=storage_key,
        mime_type=mime,
        size_bytes=len(data),
    )
    session.add(file_row)
    await session.flush()

    if item_result_id:
        r2 = await session.execute(
            select(AuditItemResultModel).where(
                AuditItemResultModel.id == item_result_id,
                AuditItemResultModel.inspection_id == audit_id,
            )
        )
        item_row = r2.scalar_one_or_none()
        if not item_row:
            raise NotFoundError("Пункт проверки не найден")
        ids = list(item_row.photo_file_ids or [])
        ids.append(str(file_row.id))
        item_row.photo_file_ids = ids

    _enqueue_compress(file_row.id)
    await session.commit()
    return {
        "file_id": str(file_row.id),
        "storage_key": storage_key,
        "mime_type": mime,
        "size_bytes": len(data),
    }


@router.post("/orgs/{org_id}/audits/{audit_id}/share")
async def audit_share(
    org_id: UUID,
    audit_id: UUID,
    session: AsyncSession = Depends(get_session),
    ctx=Depends(require_org_access),
    _=Depends(require_module("M01")),
):
    await _require_audit(session, org_id=org_id, audit_id=audit_id, owner_user_id=ctx.user_id)
    token = secrets.token_urlsafe(32)
    expires = new_share_expires_at()
    session.add(
        PublicShareTokenModel(
            token=token,
            resource_type="audit",
            resource_id=audit_id,
            expires_at=expires,
        )
    )
    await session.commit()
    return {
        "public_url": f"/api/v1/public/audit-reports/{token}",
        "expires_at": expires.isoformat() + "Z",
    }


@router.get("/public/audit-reports/{token}")
async def public_audit_report(token: str, session: AsyncSession = Depends(get_session)):
    r = await session.execute(
        select(PublicShareTokenModel).where(PublicShareTokenModel.token == token)
    )
    tok = r.scalar_one_or_none()
    if not tok:
        raise NotFoundError("Отчёт не найден")
    if not share_token_is_active(tok, now=utc_now_naive()):
        raise NotFoundError("Отчёт не найден")
    try:
        return await load_public_audit_report(session, tok)
    except LookupError:
        raise NotFoundError("Отчёт не найден") from None


@router.post("/orgs/{org_id}/audits/{audit_id}/documents/word")
async def audit_word(
    org_id: UUID,
    audit_id: UUID,
    async_job: bool = Query(False, alias="async"),
    session: AsyncSession = Depends(get_session),
    ctx: OrgAccessContext = Depends(require_org_access),
    _=Depends(require_module("M01")),
):
    audit = await _require_audit(
        session, org_id=org_id, audit_id=audit_id, owner_user_id=ctx.user_id
    )
    context = await _audit_report_context(session, org_id, audit)
    template_code = "audit.report_word"
    if async_job:
        task = enqueue_render_document(
            template_code=template_code,
            organization_id=str(org_id),
            context=context,
            owner_user_id=str(ctx.user_id),
        )
        return {"async": True, "task_id": task.id, "template_code": template_code}

    file_access = FileAccessService()
    file_ref = await file_access.save_rendered_document(
        session,
        template_code=template_code,
        owner_user_id=ctx.user_id,
        organization_id=org_id,
        context=context,
    )
    await session.commit()
    return {
        "async": False,
        "file_id": str(file_ref.id),
        "size_bytes": file_ref.size_bytes,
        "mime_type": file_ref.mime_type,
        "download_path": f"/api/v1/orgs/{org_id}/files/{file_ref.id}",
    }
