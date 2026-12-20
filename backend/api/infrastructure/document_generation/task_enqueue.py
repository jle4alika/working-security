"""Постановка задач Celery для тяжёлой генерации документов."""

from __future__ import annotations

from typing import Any

from celery.result import AsyncResult

from common.exceptions.errors import ServiceUnavailableError
from core.logging import get_logger

logger = get_logger(__name__)


def enqueue_render_document(
    *,
    template_code: str,
    organization_id: str | None = None,
    edition_id: str | None = None,
    context: dict[str, Any] | None = None,
    owner_user_id: str | None = None,
    document_pack_run_id: str | None = None,
) -> AsyncResult:
    from infrastructure.celery_workers.celery_app import celery_app

    try:
        return celery_app.send_task(
            "documents.render",
            kwargs={
                "template_code": template_code,
                "organization_id": organization_id,
                "edition_id": edition_id,
                "context": context or {},
                "owner_user_id": owner_user_id,
                "document_pack_run_id": document_pack_run_id,
            },
        )
    except Exception as exc:  # noqa: BLE001 — broker/backend недоступен
        logger.warning("enqueue_render_document failed: %s", exc)
        raise ServiceUnavailableError("Очередь задач генерации документов недоступна") from exc
