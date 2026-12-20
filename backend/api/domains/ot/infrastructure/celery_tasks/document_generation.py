"""Фоновая генерация документов с сохранением в files и storage."""

from __future__ import annotations

from typing import Any

from core.logging import get_logger
from domains.ot.infrastructure.persistence.render_persist import (
    mark_document_pack_run_ready_sync,
    persist_rendered_document_sync,
)
from infrastructure.celery_workers.celery_app import celery_app

logger = get_logger(__name__)


@celery_app.task(name="documents.render", bind=True)
def render_document_task(
    self,
    *,
    template_code: str,
    organization_id: str | None = None,
    edition_id: str | None = None,
    context: dict[str, Any] | None = None,
    owner_user_id: str | None = None,
    document_pack_run_id: str | None = None,
) -> dict[str, Any]:
    """Рендер через общий реестр; воркер пишет файл и отдаёт file_id для polling job."""

    logger.info(
        "documents.render task_id=%s template=%s org=%s",
        self.request.id,
        template_code,
        organization_id,
    )
    if not owner_user_id:
        raise ValueError("owner_user_id обязателен для сохранения файла")
    file_ref = persist_rendered_document_sync(
        template_code=template_code,
        owner_user_id=owner_user_id,
        organization_id=organization_id,
        context=context or {},
        edition_id=edition_id,
    )
    if document_pack_run_id:
        mark_document_pack_run_ready_sync(document_pack_run_id, file_ref.id)
    return {
        "task_id": self.request.id,
        "template_code": template_code,
        "organization_id": organization_id,
        "owner_user_id": owner_user_id,
        "file_id": str(file_ref.id),
        "size_bytes": file_ref.size_bytes,
        "mime_type": file_ref.mime_type,
        "status": "done",
    }
