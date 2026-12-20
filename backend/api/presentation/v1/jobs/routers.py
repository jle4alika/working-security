"""Опрос статуса фоновых задач генерации документов."""

from __future__ import annotations

from uuid import UUID

from celery.result import AsyncResult
from fastapi import APIRouter, Depends

from common.exceptions.errors import NotFoundError
from presentation.v1.dependencies.org_access import OrgAccessContext, require_org_access

router = APIRouter(tags=["jobs"])


@router.get("/orgs/{org_id}/jobs/{task_id}")
async def get_document_job(
    org_id: UUID,
    task_id: str,
    ctx: OrgAccessContext = Depends(require_org_access),
):
    result = AsyncResult(task_id)
    state = result.state
    if state in ("PENDING", "RECEIVED", "STARTED", "RETRY"):
        return {"status": "pending", "task_id": task_id}
    if state == "FAILURE":
        return {
            "status": "failed",
            "task_id": task_id,
            "error": str(result.result) if result.result else "unknown",
        }
    if state != "SUCCESS":
        return {"status": "pending", "task_id": task_id}

    data = result.result
    if not isinstance(data, dict):
        raise NotFoundError("Задача не найдена")
    if data.get("organization_id") != str(org_id):
        raise NotFoundError("Задача не найдена")
    if data.get("owner_user_id") != str(ctx.user_id):
        raise NotFoundError("Задача не найдена")

    return {
        "status": data.get("status", "done"),
        "task_id": task_id,
        "file_id": data.get("file_id"),
        "template_code": data.get("template_code"),
        "size_bytes": data.get("size_bytes"),
        "mime_type": data.get("mime_type"),
        "download_path": (
            f"/api/v1/orgs/{org_id}/files/{data['file_id']}" if data.get("file_id") else None
        ),
    }
