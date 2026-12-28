from __future__ import annotations

from datetime import UTC, date, datetime
from uuid import UUID

from fastapi import APIRouter, Depends, Query
from pydantic import BaseModel, Field
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from common.exceptions.errors import AppError, NotFoundError
from domains.ot.infrastructure.persistence.file_access import FileAccessService
from domains.ot.infrastructure.models import InstructionProjectModel
from infrastructure.document_generation.task_enqueue import enqueue_render_document
from infrastructure.postgres.session import get_session
from presentation.v1.dependencies.module_access import require_module
from presentation.v1.dependencies.org_access import OrgAccessContext, require_org_access

router = APIRouter(tags=["instructions"])

WORKFLOW_STATUSES = frozenset({"draft", "in_review", "published", "archived"})


class InstructionPatchBody(BaseModel):
    title: str | None = Field(default=None, max_length=512)
    status: str | None = Field(default=None, max_length=64)
    workflow_status: str | None = Field(default=None, max_length=32)
    review_due_date: date | None = None
    payload: dict | None = None


def _instruction_json(row: InstructionProjectModel) -> dict:
    return {
        "id": str(row.id),
        "title": row.title,
        "status": row.status,
        "workflow_status": row.workflow_status,
        "published_at": row.published_at.isoformat() if row.published_at else None,
        "review_due_date": row.review_due_date.isoformat() if row.review_due_date else None,
        "payload": row.payload,
    }


def _payload_text(payload: dict | None, key: str) -> str:
    if not payload:
        return ""
    raw = payload.get(key)
    return str(raw).strip() if raw is not None else ""


def _instruction_document_paragraphs(row: InstructionProjectModel, org_id: UUID) -> list[str]:
    payload = row.payload if isinstance(row.payload, dict) else {}
    paragraphs: list[str] = [f"Организация: {org_id}", f"Статус выпуска: {row.workflow_status}"]
    mapping = (
        ("profession", "Должность"),
        ("department", "Структурное подразделение"),
        ("approver_name", "Утвердил"),
    )
    for key, label in mapping:
        value = _payload_text(payload, key)
        if value:
            paragraphs.append(f"{label}: {value}")
    sections = (
        ("general_requirements", "1. Общие требования охраны труда"),
        ("duties", "2. Трудовые обязанности"),
        ("hazards", "3. Опасные и вредные производственные факторы"),
        ("emergency_actions", "4. Действия работника при несчастном случае и ЧС"),
    )
    for key, heading in sections:
        body = _payload_text(payload, key)
        if not body:
            continue
        paragraphs.append(heading)
        for line in body.replace("\r\n", "\n").split("\n"):
            text = line.strip()
            if text:
                paragraphs.append(text)
    if row.review_due_date:
        paragraphs.append(f"Срок пересмотра: {row.review_due_date.isoformat()}")
    return paragraphs


def _instruction_document_context(row: InstructionProjectModel, org_id: UUID) -> dict:
    return {
        "title": row.title,
        "organization_id": str(org_id),
        "project_id": str(row.id),
        "workflow_status": row.workflow_status,
        "published_at": row.published_at.isoformat() if row.published_at else None,
        "review_due_date": row.review_due_date.isoformat() if row.review_due_date else None,
        "paragraphs": _instruction_document_paragraphs(row, org_id),
    }


async def _require_instruction(
    session: AsyncSession,
    *,
    org_id: UUID,
    project_id: UUID,
    owner_user_id: UUID,
) -> InstructionProjectModel:
    r = await session.execute(
        select(InstructionProjectModel).where(
            InstructionProjectModel.id == project_id,
            InstructionProjectModel.organization_id == org_id,
            InstructionProjectModel.owner_user_id == owner_user_id,
        )
    )
    row = r.scalar_one_or_none()
    if not row:
        raise NotFoundError("Проект инструкции не найден")
    return row


@router.patch("/orgs/{org_id}/instructions/{project_id}")
async def patch_instruction(
    org_id: UUID,
    project_id: UUID,
    body: InstructionPatchBody,
    session: AsyncSession = Depends(get_session),
    ctx: OrgAccessContext = Depends(require_org_access),
    _=Depends(require_module("M03")),
):
    row = await _require_instruction(
        session, org_id=org_id, project_id=project_id, owner_user_id=ctx.user_id
    )
    if body.workflow_status is not None and body.workflow_status not in WORKFLOW_STATUSES:
        raise AppError(f"Недопустимый workflow_status: {body.workflow_status}")
    if row.workflow_status == "published" and body.workflow_status not in (
        None,
        "published",
        "archived",
    ):
        raise AppError("Опубликованную инструкцию нельзя вернуть в черновик без У")
    if body.title is not None:
        row.title = body.title
    if body.status is not None:
        row.status = body.status
    if body.workflow_status is not None:
        row.workflow_status = body.workflow_status
    if body.review_due_date is not None:
        row.review_due_date = body.review_due_date
    if body.payload is not None:
        row.payload = body.payload
    await session.commit()
    await session.refresh(row)
    return _instruction_json(row)


@router.post("/orgs/{org_id}/instructions/{project_id}/publish")
async def publish_instruction(
    org_id: UUID,
    project_id: UUID,
    session: AsyncSession = Depends(get_session),
    ctx: OrgAccessContext = Depends(require_org_access),
    _=Depends(require_module("M03")),
):
    row = await _require_instruction(
        session, org_id=org_id, project_id=project_id, owner_user_id=ctx.user_id
    )
    if row.workflow_status == "published":
        return _instruction_json(row)
    row.workflow_status = "published"
    row.published_at = datetime.now(UTC).replace(tzinfo=None)
    row.status = "active"
    await session.commit()
    await session.refresh(row)
    return _instruction_json(row)


@router.post("/orgs/{org_id}/instructions/{project_id}/documents/word")
async def instruction_word(
    org_id: UUID,
    project_id: UUID,
    async_job: bool = Query(False, alias="async"),
    session: AsyncSession = Depends(get_session),
    ctx: OrgAccessContext = Depends(require_org_access),
    _=Depends(require_module("M03")),
):
    row = await _require_instruction(
        session, org_id=org_id, project_id=project_id, owner_user_id=ctx.user_id
    )
    context = _instruction_document_context(row, org_id)
    template_code = "instructions.instruction_word"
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


@router.post("/orgs/{org_id}/instructions/{project_id}/documents/excel")
async def instruction_excel(
    org_id: UUID,
    project_id: UUID,
    session: AsyncSession = Depends(get_session),
    ctx: OrgAccessContext = Depends(require_org_access),
    _=Depends(require_module("M03")),
):
    row = await _require_instruction(
        session, org_id=org_id, project_id=project_id, owner_user_id=ctx.user_id
    )
    context = _instruction_document_context(row, org_id)
    template_code = "instructions.instruction_xlsx"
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
        "template_code": template_code,
        "file_id": str(file_ref.id),
        "size_bytes": file_ref.size_bytes,
        "mime_type": file_ref.mime_type,
        "download_path": f"/api/v1/orgs/{org_id}/files/{file_ref.id}",
    }
