from __future__ import annotations

from typing import Any
from uuid import UUID

from fastapi import APIRouter, Depends, File, Form, Query, UploadFile
from pydantic import BaseModel, Field
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from common.exceptions.errors import AppError, NotFoundError
from domains.ot.infrastructure.persistence.audit_checklist_bulk import (
    ensure_edition_exists,
    persist_checklist_rows,
    resolve_checklist_rows,
)
from presentation.v1.audit.checklist_present import checklist_item_json, edition_snapshot
from domains.ot.infrastructure.models import (
    AuditChecklistItemModel,
    AuditLogModel,
    ConfigRuleModel,
    ConnectionRequestModel,
    ReferenceEditionModel,
    SfrActivityModel,
    SpecialTariffApplicationModel,
    SubscriptionModel,
)
from infrastructure.importers.audit_checklist import (
    ParsedChecklistRow,
    parse_checklist_upload,
)
from domain.risk_assessment.risk_scale import (
    DEFAULT_RISK_THRESHOLDS,
    RULE_KEY,
    normalize_thresholds,
)
from domains.ot.infrastructure.persistence.demo_pack_app_d import import_appendix_d_demo_pack
from domains.ot.infrastructure.persistence.audit_log import record_admin_audit
from domains.users.infrastructure.models import UserModel
from infrastructure.postgres.session import get_session
from presentation.v1.admin.deps import require_admin, require_admin_read

router = APIRouter(prefix="/admin", tags=["admin"])


@router.get("/audit-log")
async def list_audit_log(
    limit: int = Query(50, ge=1, le=200),
    offset: int = Query(0, ge=0),
    actor_user_id: UUID | None = None,
    action: str | None = None,
    _: UserModel = Depends(require_admin_read),
    session: AsyncSession = Depends(get_session),
):
    filters = []
    if actor_user_id is not None:
        filters.append(AuditLogModel.actor_user_id == actor_user_id)
    if action:
        filters.append(AuditLogModel.action == action)
    count_stmt = select(func.count()).select_from(AuditLogModel)
    stmt = select(AuditLogModel).order_by(AuditLogModel.created_at.desc())
    if filters:
        count_stmt = count_stmt.where(*filters)
        stmt = stmt.where(*filters)
    total = (await session.execute(count_stmt)).scalar_one()
    rows = (await session.execute(stmt.limit(limit).offset(offset))).scalars().all()
    return {
        "total": total,
        "limit": limit,
        "offset": offset,
        "items": [
            {
                "id": str(x.id),
                "actor_user_id": str(x.actor_user_id),
                "action": x.action,
                "entity_type": x.entity_type,
                "entity_id": x.entity_id,
                "payload": x.payload,
                "created_at": x.created_at.isoformat() if x.created_at else None,
            }
            for x in rows
        ],
    }


@router.get("/leads")
async def list_leads(
    _: UserModel = Depends(require_admin_read),
    session: AsyncSession = Depends(get_session),
):
    conn = (await session.execute(select(ConnectionRequestModel))).scalars().all()
    spec = (await session.execute(select(SpecialTariffApplicationModel))).scalars().all()

    def _lead_payload(row: ConnectionRequestModel) -> dict:
        return row.payload if isinstance(row.payload, dict) else {}

    return {
        "connection": [
            {
                "id": str(x.id),
                "email": x.contact_email,
                "status": x.status,
                "kind": x.lead_kind,
                "tariff_preset": x.tariff_preset,
                "organization_name": _lead_payload(x).get("organization_name") or "",
                "contact_method": _lead_payload(x).get("contact_method") or "",
                "org_count": _lead_payload(x).get("org_count"),
            }
            for x in conn
        ],
        "special_tariff": [
            {
                "id": str(x.id),
                "email": x.contact_email,
                "status": x.status,
                "basis_type": x.basis_type,
            }
            for x in spec
        ],
    }


class LeadStatusBody(BaseModel):
    status: str = Field(pattern="^(new|in_progress|approved|rejected)$")


@router.patch("/leads/connection/{lead_id}")
async def patch_connection_lead(
    lead_id: UUID,
    body: LeadStatusBody,
    admin: UserModel = Depends(require_admin),
    session: AsyncSession = Depends(get_session),
):
    r = await session.execute(
        select(ConnectionRequestModel).where(ConnectionRequestModel.id == lead_id)
    )
    row = r.scalar_one_or_none()
    if not row:
        raise NotFoundError("Заявка не найдена")
    row.status = body.status
    await record_admin_audit(
        session,
        actor_user_id=admin.id,
        action="admin.leads.connection.patch",
        entity_type="connection_request",
        entity_id=str(lead_id),
        payload={"status": body.status},
    )
    await session.commit()
    return {"id": str(row.id), "status": row.status}


@router.patch("/leads/special-tariff/{lead_id}")
async def patch_special_tariff_lead(
    lead_id: UUID,
    body: LeadStatusBody,
    admin: UserModel = Depends(require_admin),
    session: AsyncSession = Depends(get_session),
):
    r = await session.execute(
        select(SpecialTariffApplicationModel).where(SpecialTariffApplicationModel.id == lead_id)
    )
    row = r.scalar_one_or_none()
    if not row:
        raise NotFoundError("Заявка не найдена")
    row.status = body.status
    await record_admin_audit(
        session,
        actor_user_id=admin.id,
        action="admin.leads.special_tariff.patch",
        entity_type="special_tariff_application",
        entity_id=str(lead_id),
        payload={"status": body.status},
    )
    await session.commit()
    return {"id": str(row.id), "status": row.status}


class ActivateSubBody(BaseModel):
    user_id: UUID
    tariff_code: str


@router.post("/subscription/activate")
async def admin_activate_subscription(
    body: ActivateSubBody,
    admin: UserModel = Depends(require_admin),
    session: AsyncSession = Depends(get_session),
):
    sub = (
        await session.execute(
            select(SubscriptionModel).where(SubscriptionModel.user_id == body.user_id)
        )
    ).scalar_one_or_none()
    if not sub:
        sub = SubscriptionModel(user_id=body.user_id, tariff_code=body.tariff_code, status="active")
        session.add(sub)
    else:
        sub.tariff_code = body.tariff_code
        sub.status = "active"
        sub.pending_tariff_code = None
    await record_admin_audit(
        session,
        actor_user_id=admin.id,
        action="admin.subscription.activate",
        entity_type="subscription",
        entity_id=str(body.user_id),
        payload={"tariff_code": body.tariff_code},
    )
    await session.commit()
    return {"user_id": str(body.user_id), "tariff_code": body.tariff_code}


class ChecklistCreateBody(BaseModel):
    text: str = Field(min_length=1)
    edition_id: UUID | None = None
    industry_block: str = ""
    penalties: dict[str, Any] = Field(default_factory=dict)


class ChecklistImportBody(BaseModel):
    items: list[ChecklistCreateBody] = Field(min_length=1)


class ChecklistPatchBody(BaseModel):
    text: str | None = None
    edition_id: UUID | None = None
    industry_block: str | None = None
    penalties: dict[str, Any] | None = None


async def _load_editions_for_items(
    session: AsyncSession,
    rows: list[AuditChecklistItemModel],
) -> dict[UUID, ReferenceEditionModel]:
    edition_ids = {row.edition_id for row in rows if row.edition_id}
    if not edition_ids:
        return {}
    r = await session.execute(
        select(ReferenceEditionModel).where(ReferenceEditionModel.id.in_(edition_ids))
    )
    return {e.id: e for e in r.scalars().all()}


def _body_rows_to_parsed(items: list[ChecklistCreateBody]) -> list[ParsedChecklistRow]:
    return [
        ParsedChecklistRow(
            line=idx,
            text=item.text,
            industry_block=item.industry_block,
            edition_id=item.edition_id,
            penalties=item.penalties,
        )
        for idx, item in enumerate(items, start=1)
    ]


async def _import_checklist_core(
    session: AsyncSession,
    *,
    admin: UserModel,
    parsed: list[ParsedChecklistRow],
) -> list[AuditChecklistItemModel]:
    resolved = await resolve_checklist_rows(session, parsed)
    try:
        created = await persist_checklist_rows(session, resolved)
        await record_admin_audit(
            session,
            actor_user_id=admin.id,
            action="admin.audit_checklist.import",
            entity_type="audit_checklist_item",
            payload={"imported_count": len(created)},
        )
        await session.commit()
    except Exception:
        await session.rollback()
        raise
    for row in created:
        await session.refresh(row)
    return created


@router.get("/reference-editions")
async def list_reference_editions(
    _: UserModel = Depends(require_admin_read),
    session: AsyncSession = Depends(get_session),
):
    rows = (await session.execute(select(ReferenceEditionModel))).scalars().all()
    return [edition_snapshot(x) for x in rows]


class SfrActivityBody(BaseModel):
    code: str = Field(min_length=1, max_length=32)
    title: str = Field(min_length=1, max_length=512)
    norm_ref: str = ""
    is_active: bool = True


@router.get("/sfr/activities")
async def list_sfr_activities(
    _: UserModel = Depends(require_admin_read),
    session: AsyncSession = Depends(get_session),
):
    rows = (await session.execute(select(SfrActivityModel))).scalars().all()
    return [
        {
            "id": str(x.id),
            "code": x.code,
            "title": x.title,
            "norm_ref": x.norm_ref,
            "is_active": x.is_active,
        }
        for x in rows
    ]


@router.post("/sfr/activities", status_code=201)
async def create_sfr_activity(
    body: SfrActivityBody,
    admin: UserModel = Depends(require_admin),
    session: AsyncSession = Depends(get_session),
):
    row = SfrActivityModel(
        code=body.code,
        title=body.title,
        norm_ref=body.norm_ref,
        is_active=body.is_active,
    )
    session.add(row)
    await session.flush()
    await record_admin_audit(
        session,
        actor_user_id=admin.id,
        action="admin.sfr_activity.create",
        entity_type="sfr_activity",
        entity_id=str(row.id),
        payload={"code": body.code},
    )
    await session.commit()
    await session.refresh(row)
    return {
        "id": str(row.id),
        "code": row.code,
        "title": row.title,
        "norm_ref": row.norm_ref,
        "is_active": row.is_active,
    }


@router.post("/demo-pack/app-d/import", status_code=201)
async def import_demo_pack_appendix_d(
    admin: UserModel = Depends(require_admin),
    session: AsyncSession = Depends(get_session),
):
    """Демо-наполнение приложения Д: юр. документы, формы, пункты чек-листа (идемпотентно)."""
    counts = await import_appendix_d_demo_pack(session)
    await record_admin_audit(
        session,
        actor_user_id=admin.id,
        action="admin.demo_pack.app_d.import",
        entity_type="demo_pack",
        entity_id="app_d",
        payload=counts,
    )
    await session.commit()
    return {"pack": "app_d", **counts}


@router.get("/audit-checklist")
async def list_checklist_items(
    _: UserModel = Depends(require_admin_read),
    session: AsyncSession = Depends(get_session),
    edition_id: UUID | None = None,
    industry_block: str | None = None,
):
    stmt = select(AuditChecklistItemModel)
    if edition_id is not None:
        stmt = stmt.where(AuditChecklistItemModel.edition_id == edition_id)
    if industry_block is not None:
        stmt = stmt.where(AuditChecklistItemModel.industry_block == industry_block)
    rows = (await session.execute(stmt)).scalars().all()
    editions = await _load_editions_for_items(session, rows)
    return [
        checklist_item_json(x, edition=editions.get(x.edition_id) if x.edition_id else None)
        for x in rows
    ]


@router.post("/audit-checklist", status_code=201)
async def create_checklist_item(
    body: ChecklistCreateBody,
    admin: UserModel = Depends(require_admin),
    session: AsyncSession = Depends(get_session),
):
    await ensure_edition_exists(session, body.edition_id)
    row = AuditChecklistItemModel(
        text=body.text,
        edition_id=body.edition_id,
        industry_block=body.industry_block,
        penalties=body.penalties,
    )
    session.add(row)
    await session.flush()
    await record_admin_audit(
        session,
        actor_user_id=admin.id,
        action="admin.audit_checklist.create",
        entity_type="audit_checklist_item",
        entity_id=str(row.id),
        payload={"text": body.text[:120]},
    )
    await session.commit()
    await session.refresh(row)
    editions = await _load_editions_for_items(session, [row])
    return checklist_item_json(
        row, edition=editions.get(row.edition_id) if row.edition_id else None
    )


@router.post("/audit-checklist/import", status_code=201)
async def import_checklist_items(
    body: ChecklistImportBody,
    admin: UserModel = Depends(require_admin),
    session: AsyncSession = Depends(get_session),
):
    created = await _import_checklist_core(
        session, admin=admin, parsed=_body_rows_to_parsed(body.items)
    )
    editions = await _load_editions_for_items(session, created)
    return {
        "imported_count": len(created),
        "items": [
            checklist_item_json(x, edition=editions.get(x.edition_id) if x.edition_id else None)
            for x in created
        ],
    }


@router.post("/audit-checklist/import/file", status_code=201)
async def import_checklist_items_file(
    admin: UserModel = Depends(require_admin),
    session: AsyncSession = Depends(get_session),
    file: UploadFile = File(...),
    default_edition_id: UUID | None = Form(default=None),
):
    content = await file.read()
    if not content:
        raise AppError("Файл пуст")
    parsed = parse_checklist_upload(
        content,
        filename=file.filename or "",
        content_type=file.content_type,
        default_edition_id=default_edition_id,
    )
    if default_edition_id is not None:
        await ensure_edition_exists(session, default_edition_id)
    created = await _import_checklist_core(session, admin=admin, parsed=parsed)
    editions = await _load_editions_for_items(session, created)
    return {
        "imported_count": len(created),
        "items": [
            checklist_item_json(x, edition=editions.get(x.edition_id) if x.edition_id else None)
            for x in created
        ],
    }


@router.patch("/audit-checklist/{item_id}")
async def patch_checklist_item(
    item_id: UUID,
    body: ChecklistPatchBody,
    admin: UserModel = Depends(require_admin),
    session: AsyncSession = Depends(get_session),
):
    r = await session.execute(
        select(AuditChecklistItemModel).where(AuditChecklistItemModel.id == item_id)
    )
    row = r.scalar_one_or_none()
    if not row:
        raise NotFoundError("Пункт чек-листа не найден")
    if body.text is not None:
        row.text = body.text
    if body.edition_id is not None:
        await ensure_edition_exists(session, body.edition_id)
        row.edition_id = body.edition_id
    if body.industry_block is not None:
        row.industry_block = body.industry_block
    if body.penalties is not None:
        row.penalties = body.penalties
    await record_admin_audit(
        session,
        actor_user_id=admin.id,
        action="admin.audit_checklist.patch",
        entity_type="audit_checklist_item",
        entity_id=str(item_id),
        payload=body.model_dump(exclude_unset=True),
    )
    await session.commit()
    await session.refresh(row)
    editions = await _load_editions_for_items(session, [row])
    return checklist_item_json(
        row, edition=editions.get(row.edition_id) if row.edition_id else None
    )


@router.delete("/audit-checklist/{item_id}", status_code=200)
async def delete_checklist_item(
    item_id: UUID,
    admin: UserModel = Depends(require_admin),
    session: AsyncSession = Depends(get_session),
):
    r = await session.execute(
        select(AuditChecklistItemModel).where(AuditChecklistItemModel.id == item_id)
    )
    row = r.scalar_one_or_none()
    if not row:
        raise NotFoundError("Пункт чек-листа не найден")
    snapshot = {
        "text": row.text,
        "edition_id": str(row.edition_id) if row.edition_id else None,
        "industry_block": row.industry_block,
    }
    await session.delete(row)
    await record_admin_audit(
        session,
        actor_user_id=admin.id,
        action="admin.audit_checklist.delete",
        entity_type="audit_checklist_item",
        entity_id=str(item_id),
        payload=snapshot,
    )
    await session.commit()
    return {"deleted": True, "id": str(item_id)}


class SfrActivityPatchBody(BaseModel):
    title: str | None = Field(default=None, min_length=1, max_length=512)
    norm_ref: str | None = None
    is_active: bool | None = None


@router.patch("/sfr/activities/{activity_id}")
async def patch_sfr_activity(
    activity_id: UUID,
    body: SfrActivityPatchBody,
    admin: UserModel = Depends(require_admin),
    session: AsyncSession = Depends(get_session),
):
    r = await session.execute(select(SfrActivityModel).where(SfrActivityModel.id == activity_id))
    row = r.scalar_one_or_none()
    if not row:
        raise NotFoundError("Мероприятие СФР не найдено")
    if body.title is not None:
        row.title = body.title
    if body.norm_ref is not None:
        row.norm_ref = body.norm_ref
    if body.is_active is not None:
        row.is_active = body.is_active
    await record_admin_audit(
        session,
        actor_user_id=admin.id,
        action="admin.sfr_activity.patch",
        entity_type="sfr_activity",
        entity_id=str(activity_id),
        payload=body.model_dump(exclude_unset=True),
    )
    await session.commit()
    await session.refresh(row)
    return {
        "id": str(row.id),
        "code": row.code,
        "title": row.title,
        "norm_ref": row.norm_ref,
        "is_active": row.is_active,
    }


@router.delete("/sfr/activities/{activity_id}", status_code=200)
async def delete_sfr_activity(
    activity_id: UUID,
    admin: UserModel = Depends(require_admin),
    session: AsyncSession = Depends(get_session),
):
    r = await session.execute(select(SfrActivityModel).where(SfrActivityModel.id == activity_id))
    row = r.scalar_one_or_none()
    if not row:
        raise NotFoundError("Мероприятие СФР не найдено")
    snapshot = {
        "code": row.code,
        "title": row.title,
        "norm_ref": row.norm_ref,
        "is_active": row.is_active,
    }
    await session.delete(row)
    await record_admin_audit(
        session,
        actor_user_id=admin.id,
        action="admin.sfr_activity.delete",
        entity_type="sfr_activity",
        entity_id=str(activity_id),
        payload=snapshot,
    )
    await session.commit()
    return {"deleted": True, "id": str(activity_id)}


class RiskLevelsBody(BaseModel):
    levels: list[dict[str, Any]] = Field(min_length=1)


@router.get("/risk-levels")
async def get_risk_levels(
    _: UserModel = Depends(require_admin_read),
    session: AsyncSession = Depends(get_session),
):
    r = await session.execute(
        select(ConfigRuleModel).where(ConfigRuleModel.rule_key == RULE_KEY).limit(1)
    )
    rule = r.scalar_one_or_none()
    levels = normalize_thresholds(rule.value if rule else None)
    return {"levels": levels, "defaults": DEFAULT_RISK_THRESHOLDS}


@router.patch("/risk-levels")
async def patch_risk_levels(
    body: RiskLevelsBody,
    admin: UserModel = Depends(require_admin),
    session: AsyncSession = Depends(get_session),
):
    for level in body.levels:
        if "min" not in level or "max" not in level:
            raise AppError("Каждый уровень должен содержать min и max")
    r = await session.execute(
        select(ConfigRuleModel).where(ConfigRuleModel.rule_key == RULE_KEY).limit(1)
    )
    rule = r.scalar_one_or_none()
    value = {"levels": body.levels}
    if rule:
        rule.value = value
    else:
        session.add(ConfigRuleModel(rule_key=RULE_KEY, value=value))
    await record_admin_audit(
        session,
        actor_user_id=admin.id,
        action="admin.risk_levels.patch",
        entity_type="config_rule",
        entity_id=RULE_KEY,
        payload={"levels_count": len(body.levels)},
    )
    await session.commit()
    return {"levels": body.levels}
