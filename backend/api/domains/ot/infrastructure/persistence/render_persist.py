"""Сохранение результата рендера из синхронного Celery-воркера."""

from __future__ import annotations

import asyncio
import uuid
from typing import Any

from sqlalchemy import select

from domains.ot.infrastructure.models import DocumentPackRunModel
from domains.ot.infrastructure.persistence.file_access import FileAccessService, FileReference
from infrastructure.postgres.session import session_maker


async def _save_rendered_async(
    *,
    template_code: str,
    owner_user_id: uuid.UUID,
    organization_id: uuid.UUID | None,
    context: dict[str, Any] | None,
    edition_id: str | None,
) -> FileReference:
    async with session_maker() as session:
        service = FileAccessService()
        ref = await service.save_rendered_document(
            session,
            template_code=template_code,
            owner_user_id=owner_user_id,
            organization_id=organization_id,
            context=context,
            edition_id=edition_id,
        )
        await session.commit()
        return ref


def persist_rendered_document_sync(
    *,
    template_code: str,
    owner_user_id: str,
    organization_id: str | None,
    context: dict[str, Any] | None = None,
    edition_id: str | None = None,
) -> FileReference:
    return asyncio.run(
        _save_rendered_async(
            template_code=template_code,
            owner_user_id=uuid.UUID(owner_user_id),
            organization_id=uuid.UUID(organization_id) if organization_id else None,
            context=context,
            edition_id=edition_id,
        )
    )


async def _mark_pack_run_ready(run_id: uuid.UUID, file_id: uuid.UUID) -> None:
    async with session_maker() as session:
        r = await session.execute(
            select(DocumentPackRunModel).where(DocumentPackRunModel.id == run_id)
        )
        row = r.scalar_one_or_none()
        if not row:
            return
        row.status = "ready"
        payload = dict(row.payload or {})
        payload["archive_file_id"] = str(file_id)
        row.payload = payload
        await session.commit()


def mark_document_pack_run_ready_sync(document_pack_run_id: str, file_id: uuid.UUID) -> None:
    asyncio.run(_mark_pack_run_ready(uuid.UUID(document_pack_run_id), file_id))
