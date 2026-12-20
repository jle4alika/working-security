"""Офлайн batch-sync проверок М01."""

from __future__ import annotations

import uuid
from typing import Any

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from domain.audit.policies import SyncConflictPolicy, default_sync_conflict_policy
from domains.ot.infrastructure.models import AuditInspectionModel, AuditItemResultModel


async def sync_audit_batch(
    session: AsyncSession,
    *,
    organization_id: uuid.UUID,
    owner_user_id: uuid.UUID,
    items: list[dict[str, Any]],
    policy: SyncConflictPolicy | None = None,
) -> dict[str, Any]:
    conflict_policy = policy or default_sync_conflict_policy
    synced: list[dict[str, Any]] = []
    skipped: list[dict[str, Any]] = []

    for raw in items:
        client_id = raw.get("client_id")
        if not client_id:
            row = _new_inspection(organization_id, owner_user_id, raw)
            session.add(row)
            await session.flush()
            await _upsert_item_results(
                session,
                row.id,
                raw.get("item_results") or [],
                policy=conflict_policy,
            )
            synced.append({"client_id": None, "server_id": str(row.id), "action": "created"})
            continue

        existing = await _find_by_client_id(session, organization_id, str(client_id))
        if existing is None:
            row = _new_inspection(organization_id, owner_user_id, raw)
            row.client_id = str(client_id)
            session.add(row)
            await session.flush()
            await _upsert_item_results(
                session,
                row.id,
                raw.get("item_results") or [],
                inspection_client_id=str(client_id),
                policy=conflict_policy,
            )
            synced.append(
                {"client_id": str(client_id), "server_id": str(row.id), "action": "created"}
            )
            continue

        if conflict_policy.should_apply_incoming(
            incoming=raw,
            server_updated_at=existing.updated_at,
        ):
            _apply_inspection_fields(existing, raw)
            await _upsert_item_results(
                session,
                existing.id,
                raw.get("item_results") or [],
                inspection_client_id=str(client_id),
                policy=conflict_policy,
            )
            synced.append(
                {
                    "client_id": str(client_id),
                    "server_id": str(existing.id),
                    "action": "updated",
                }
            )
        else:
            skipped.append(
                {
                    "client_id": str(client_id),
                    "server_id": str(existing.id),
                    "reason": "conflict_server_kept",
                }
            )

    return {"synced": synced, "skipped": skipped, "synced_count": len(synced)}


async def _find_by_client_id(
    session: AsyncSession,
    organization_id: uuid.UUID,
    client_id: str,
) -> AuditInspectionModel | None:
    r = await session.execute(
        select(AuditInspectionModel).where(
            AuditInspectionModel.organization_id == organization_id,
            AuditInspectionModel.client_id == client_id,
        )
    )
    return r.scalar_one_or_none()


def _new_inspection(
    organization_id: uuid.UUID,
    owner_user_id: uuid.UUID,
    item: dict[str, Any],
) -> AuditInspectionModel:
    row = AuditInspectionModel(
        organization_id=organization_id,
        owner_user_id=owner_user_id,
        title=item.get("title", "Офлайн проверка"),
        status=item.get("status", "synced"),
        payload=item,
    )
    if item.get("client_id"):
        row.client_id = str(item["client_id"])
    return row


def _apply_inspection_fields(row: AuditInspectionModel, item: dict[str, Any]) -> None:
    if "title" in item:
        row.title = str(item["title"])
    if "status" in item:
        row.status = str(item["status"])
    row.payload = item


async def _upsert_item_results(
    session: AsyncSession,
    inspection_id: uuid.UUID,
    item_results: list[dict[str, Any]],
    *,
    inspection_client_id: str | None = None,
    policy: SyncConflictPolicy | None = None,
) -> None:
    conflict_policy = policy or default_sync_conflict_policy
    for entry in item_results:
        client_id = entry.get("client_id")
        if not client_id:
            session.add(_map_item_result(inspection_id, entry))
            continue
        r = await session.execute(
            select(AuditItemResultModel).where(
                AuditItemResultModel.inspection_id == inspection_id,
                AuditItemResultModel.client_id == str(client_id),
            )
        )
        existing = r.scalar_one_or_none()
        if existing is None:
            row = _map_item_result(inspection_id, entry)
            row.client_id = str(client_id)
            session.add(row)
        else:
            if conflict_policy.should_apply_incoming(
                incoming=entry,
                server_updated_at=existing.updated_at,
            ):
                _apply_item_result_fields(existing, entry)
        if inspection_client_id:
            _ = inspection_client_id  # зарезервировано для логов/аудита


def _map_item_result(inspection_id: uuid.UUID, entry: dict[str, Any]) -> AuditItemResultModel:
    checklist_id = entry.get("checklist_item_id")
    return AuditItemResultModel(
        inspection_id=inspection_id,
        checklist_item_id=uuid.UUID(str(checklist_id)) if checklist_id else None,
        answer=str(entry.get("answer", "")),
        legal_basis=str(entry.get("legal_basis", entry.get("basis", ""))),
        penalties=entry.get("penalties") or {},
        photo_file_ids=entry.get("photo_file_ids") or [],
    )


def _apply_item_result_fields(row: AuditItemResultModel, entry: dict[str, Any]) -> None:
    if "checklist_item_id" in entry:
        cid = entry.get("checklist_item_id")
        row.checklist_item_id = uuid.UUID(str(cid)) if cid else None
    if "answer" in entry:
        row.answer = str(entry["answer"])
    if "legal_basis" in entry or "basis" in entry:
        row.legal_basis = str(entry.get("legal_basis", entry.get("basis", "")))
    if "penalties" in entry:
        row.penalties = entry["penalties"] or {}
    if "photo_file_ids" in entry:
        row.photo_file_ids = entry["photo_file_ids"] or []
