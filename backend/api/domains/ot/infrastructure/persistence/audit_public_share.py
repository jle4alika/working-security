"""Публичная ссылка на отчёт М01: TTL и урезанный состав без сырого payload."""

from __future__ import annotations

from datetime import UTC, datetime, timedelta
from typing import Any
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from core.config import settings
from domains.ot.infrastructure.models import (
    AuditInspectionModel,
    AuditItemResultModel,
    PublicShareTokenModel,
    ViolationRemediationPlanModel,
)


def utc_now_naive() -> datetime:
    return datetime.now(UTC).replace(tzinfo=None)


def new_share_expires_at() -> datetime:
    """Срок из конфига приложения (до фиксации срока в У / config_rules)."""
    return utc_now_naive() + timedelta(days=settings.PUBLIC_AUDIT_SHARE_TTL_DAYS)


def share_token_is_active(tok: PublicShareTokenModel, *, now: datetime | None = None) -> bool:
    now = now or utc_now_naive()
    return not (tok.expires_at and tok.expires_at < now)


def _penalties_from_items(item_rows: list[AuditItemResultModel]) -> dict[str, int]:
    totals = {"dl": 0, "ip": 0, "ul": 0}
    for row in item_rows:
        for key in totals:
            value = (row.penalties or {}).get(key)
            if isinstance(value, (int, float)):
                totals[key] += int(value)
    return totals


def _public_items(
    item_rows: list[AuditItemResultModel],
    checklist_texts: dict[UUID, str],
) -> list[dict[str, Any]]:
    items: list[dict[str, Any]] = []
    for row in item_rows:
        text = checklist_texts.get(row.checklist_item_id) if row.checklist_item_id else ""
        items.append(
            {
                "text": text or "",
                "answer": row.answer,
                "legal_basis": row.legal_basis,
                "penalties": row.penalties or {},
            }
        )
    return items


async def load_public_audit_report(
    session: AsyncSession,
    tok: PublicShareTokenModel,
) -> dict[str, Any]:
    r2 = await session.execute(
        select(AuditInspectionModel).where(AuditInspectionModel.id == tok.resource_id)
    )
    audit = r2.scalar_one_or_none()
    if not audit:
        raise LookupError("audit_missing")

    r_items = await session.execute(
        select(AuditItemResultModel).where(AuditItemResultModel.inspection_id == audit.id)
    )
    item_rows = list(r_items.scalars().all())
    checklist_ids = {row.checklist_item_id for row in item_rows if row.checklist_item_id}
    checklist_texts: dict[UUID, str] = {}
    if checklist_ids:
        from domains.ot.infrastructure.models import AuditChecklistItemModel

        r_cl = await session.execute(
            select(AuditChecklistItemModel).where(AuditChecklistItemModel.id.in_(checklist_ids))
        )
        checklist_texts = {row.id: row.text for row in r_cl.scalars().all()}

    payload = audit.payload or {}
    penalties = payload.get("penalties") or _penalties_from_items(item_rows)

    r_plan = await session.execute(
        select(ViolationRemediationPlanModel).where(
            ViolationRemediationPlanModel.inspection_id == audit.id
        )
    )
    plan = r_plan.scalar_one_or_none()
    remediation_status = plan.status if plan else None

    inspection_date = payload.get("inspection_date") or payload.get("date")

    return {
        "resource_type": tok.resource_type,
        "expires_at": tok.expires_at.isoformat() + "Z" if tok.expires_at else None,
        "audit": {
            "title": audit.title,
            "status": audit.status,
            "inspection_date": inspection_date,
            "penalties": penalties,
            "items": _public_items(item_rows, checklist_texts),
            "remediation_status": remediation_status,
        },
    }
