from __future__ import annotations

from datetime import UTC, date, datetime
from uuid import UUID

from fastapi import APIRouter, Depends, File, Form, UploadFile
from pydantic import BaseModel, Field
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from core.config import settings
from common.exceptions.errors import AppError, NotFoundError
from domain.incidents.case_workflow import (
    CASE_KINDS,
    DEFAULT_STAGE_TEMPLATES,
    SEVERITIES,
    WORKFLOW_STATUSES,
    can_transition,
    days_without_accident,
    investigation_deadline,
)
from domains.ot.infrastructure.models import (
    FileObjectModel,
    IncidentAttachmentModel,
    IncidentCaseModel,
    IncidentStageModel,
)
from domains.ot.infrastructure.persistence.file_access import FileAccessService
from common.domain.events import IncidentCreatedEvent
from infrastructure.events.domain_publisher import publish_domain_event
from infrastructure.files.local_storage import LocalFileStorage
from infrastructure.postgres.session import get_session
from infrastructure.rabbitmq.queue_names import QUEUE_INCIDENT_CREATED
from presentation.v1.dependencies.module_access import require_module
from presentation.v1.dependencies.org_access import OrgAccessContext, require_org_access

router = APIRouter(tags=["incidents"])


class IncidentCreateBody(BaseModel):
    title: str = Field(min_length=1, max_length=512)
    status: str = Field(default="active", max_length=64)
    case_kind: str = Field(default="dangerous_situation", max_length=32)
    incident_date: date | None = None
    severity: str = Field(default="low", max_length=16)
    payload: dict = Field(default_factory=dict)


class IncidentPatchBody(BaseModel):
    title: str | None = Field(default=None, max_length=512)
    status: str | None = Field(default=None, max_length=64)
    case_kind: str | None = Field(default=None, max_length=32)
    workflow_status: str | None = Field(default=None, max_length=32)
    incident_date: date | None = None
    severity: str | None = Field(default=None, max_length=16)
    payload: dict | None = None


class StageCompleteBody(BaseModel):
    completed_at: datetime | None = None


class AttachmentBody(BaseModel):
    file_id: UUID
    caption: str = ""


def _case_json(row: IncidentCaseModel) -> dict:
    return {
        "id": str(row.id),
        "title": row.title,
        "status": row.status,
        "case_kind": row.case_kind,
        "workflow_status": row.workflow_status,
        "incident_date": row.incident_date.isoformat() if row.incident_date else None,
        "severity": row.severity,
        "investigation_due_at": (
            row.investigation_due_at.isoformat() if row.investigation_due_at else None
        ),
        "extension_count": row.extension_count,
        "payload": row.payload,
    }


async def _require_case(
    session: AsyncSession,
    *,
    org_id: UUID,
    case_id: UUID,
    owner_user_id: UUID,
) -> IncidentCaseModel:
    r = await session.execute(
        select(IncidentCaseModel).where(
            IncidentCaseModel.id == case_id,
            IncidentCaseModel.organization_id == org_id,
            IncidentCaseModel.owner_user_id == owner_user_id,
        )
    )
    row = r.scalar_one_or_none()
    if not row:
        raise NotFoundError("Случай не найден")
    return row


async def _seed_stages(session: AsyncSession, case: IncidentCaseModel) -> None:
    templates = DEFAULT_STAGE_TEMPLATES.get(case.case_kind, [])
    for idx, (key, title, urgent) in enumerate(templates):
        session.add(
            IncidentStageModel(
                case_id=case.id,
                stage_key=key,
                title=title,
                sort_order=idx,
                is_urgent=urgent,
            )
        )


@router.patch("/orgs/{org_id}/incidents/{case_id}")
async def patch_incident(
    org_id: UUID,
    case_id: UUID,
    body: IncidentPatchBody,
    session: AsyncSession = Depends(get_session),
    ctx: OrgAccessContext = Depends(require_org_access),
    _=Depends(require_module("M13")),
):
    row = await _require_case(session, org_id=org_id, case_id=case_id, owner_user_id=ctx.user_id)
    if row.workflow_status == "closed":
        raise AppError("Закрытый случай нельзя редактировать")
    if body.case_kind is not None and body.case_kind not in CASE_KINDS:
        raise AppError(f"Недопустимый case_kind: {body.case_kind}")
    if body.severity is not None and body.severity not in SEVERITIES:
        raise AppError(f"Недопустимая severity: {body.severity}")
    if body.workflow_status is not None:
        if body.workflow_status not in WORKFLOW_STATUSES:
            raise AppError(f"Недопустимый workflow_status: {body.workflow_status}")
        if body.workflow_status != row.workflow_status and not can_transition(
            row.workflow_status, body.workflow_status
        ):
            raise AppError(f"Переход {row.workflow_status} → {body.workflow_status} недопустим")
    if body.title is not None:
        row.title = body.title
    if body.status is not None:
        row.status = body.status
    if body.case_kind is not None:
        row.case_kind = body.case_kind
    if body.workflow_status is not None:
        row.workflow_status = body.workflow_status
    if body.incident_date is not None:
        row.incident_date = body.incident_date
    if body.severity is not None:
        row.severity = body.severity
    if body.payload is not None:
        row.payload = body.payload
    if row.incident_date and row.investigation_due_at is None:
        base_dt = datetime.combine(row.incident_date, datetime.min.time())
        row.investigation_due_at = investigation_deadline(base_dt, extensions=row.extension_count)
    await session.commit()
    await session.refresh(row)
    return _case_json(row)


@router.post("/orgs/{org_id}/incidents/{case_id}/init-stages")
async def init_incident_stages(
    org_id: UUID,
    case_id: UUID,
    session: AsyncSession = Depends(get_session),
    ctx: OrgAccessContext = Depends(require_org_access),
    _=Depends(require_module("M13")),
):
    row = await _require_case(session, org_id=org_id, case_id=case_id, owner_user_id=ctx.user_id)
    existing = (
        await session.execute(
            select(func.count())
            .select_from(IncidentStageModel)
            .where(IncidentStageModel.case_id == case_id)
        )
    ).scalar_one()
    if existing:
        raise AppError("Этапы уже созданы")
    await _seed_stages(session, row)
    await session.commit()
    return {"ok": True}


@router.get("/orgs/{org_id}/incidents/{case_id}/stages")
async def list_incident_stages(
    org_id: UUID,
    case_id: UUID,
    session: AsyncSession = Depends(get_session),
    ctx: OrgAccessContext = Depends(require_org_access),
    _=Depends(require_module("M13")),
):
    await _require_case(session, org_id=org_id, case_id=case_id, owner_user_id=ctx.user_id)
    r = await session.execute(
        select(IncidentStageModel)
        .where(IncidentStageModel.case_id == case_id)
        .order_by(IncidentStageModel.sort_order)
    )
    return [
        {
            "id": str(s.id),
            "stage_key": s.stage_key,
            "title": s.title,
            "sort_order": s.sort_order,
            "is_urgent": s.is_urgent,
            "due_at": s.due_at.isoformat() if s.due_at else None,
            "completed_at": s.completed_at.isoformat() if s.completed_at else None,
        }
        for s in r.scalars()
    ]


@router.post("/orgs/{org_id}/incidents/{case_id}/stages/{stage_id}/complete")
async def complete_incident_stage(
    org_id: UUID,
    case_id: UUID,
    stage_id: UUID,
    body: StageCompleteBody,
    session: AsyncSession = Depends(get_session),
    ctx: OrgAccessContext = Depends(require_org_access),
    _=Depends(require_module("M13")),
):
    await _require_case(session, org_id=org_id, case_id=case_id, owner_user_id=ctx.user_id)
    r = await session.execute(
        select(IncidentStageModel).where(
            IncidentStageModel.id == stage_id,
            IncidentStageModel.case_id == case_id,
        )
    )
    stage = r.scalar_one_or_none()
    if not stage:
        raise NotFoundError("Этап не найден")
    stage.completed_at = body.completed_at or datetime.now(UTC).replace(tzinfo=None)
    await session.commit()
    return {"id": str(stage.id), "completed_at": stage.completed_at.isoformat()}


@router.post("/orgs/{org_id}/incidents/{case_id}/extend-investigation")
async def extend_investigation(
    org_id: UUID,
    case_id: UUID,
    session: AsyncSession = Depends(get_session),
    ctx: OrgAccessContext = Depends(require_org_access),
    _=Depends(require_module("M13")),
):
    row = await _require_case(session, org_id=org_id, case_id=case_id, owner_user_id=ctx.user_id)
    if row.workflow_status not in ("registered", "investigation"):
        raise AppError("Продление только на этапе расследования")
    row.extension_count += 1
    if row.incident_date:
        base_dt = datetime.combine(row.incident_date, datetime.min.time())
        row.investigation_due_at = investigation_deadline(base_dt, extensions=row.extension_count)
    await session.commit()
    await session.refresh(row)
    return _case_json(row)


@router.get("/orgs/{org_id}/incidents/{case_id}/attachments")
async def list_incident_attachments(
    org_id: UUID,
    case_id: UUID,
    session: AsyncSession = Depends(get_session),
    ctx: OrgAccessContext = Depends(require_org_access),
    _=Depends(require_module("M13")),
):
    await _require_case(session, org_id=org_id, case_id=case_id, owner_user_id=ctx.user_id)
    r = await session.execute(
        select(IncidentAttachmentModel, FileObjectModel)
        .join(FileObjectModel, IncidentAttachmentModel.file_id == FileObjectModel.id)
        .where(IncidentAttachmentModel.case_id == case_id)
        .order_by(IncidentAttachmentModel.created_at.desc())
    )
    return [
        {
            "id": str(att.id),
            "file_id": str(att.file_id),
            "caption": att.caption,
            "mime_type": f.mime_type,
            "size_bytes": f.size_bytes,
            "created_at": att.created_at.isoformat() if att.created_at else None,
            "download_path": f"/api/v1/orgs/{org_id}/files/{f.id}",
        }
        for att, f in r.all()
    ]


@router.post("/orgs/{org_id}/incidents/{case_id}/attachments", status_code=201)
async def add_incident_attachment(
    org_id: UUID,
    case_id: UUID,
    body: AttachmentBody,
    session: AsyncSession = Depends(get_session),
    ctx: OrgAccessContext = Depends(require_org_access),
    _=Depends(require_module("M13")),
):
    await _require_case(session, org_id=org_id, case_id=case_id, owner_user_id=ctx.user_id)
    att = IncidentAttachmentModel(case_id=case_id, file_id=body.file_id, caption=body.caption)
    session.add(att)
    await session.commit()
    await session.refresh(att)
    return {"id": str(att.id), "file_id": str(att.file_id), "caption": att.caption}


_INCIDENT_ATTACHMENT_MIMES = {
    "application/pdf",
    "application/msword",
    "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
    "application/vnd.ms-excel",
    "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
    "image/jpeg",
    "image/png",
    "image/webp",
    "text/plain",
}


@router.post("/orgs/{org_id}/incidents/{case_id}/attachments/upload", status_code=201)
async def upload_incident_attachment(
    org_id: UUID,
    case_id: UUID,
    file: UploadFile = File(...),
    caption: str = Form(default=""),
    session: AsyncSession = Depends(get_session),
    ctx: OrgAccessContext = Depends(require_org_access),
    _=Depends(require_module("M13")),
):
    await _require_case(session, org_id=org_id, case_id=case_id, owner_user_id=ctx.user_id)
    data = await file.read()
    if len(data) > settings.AUDIT_MAX_PHOTO_BYTES:
        raise AppError("Файл слишком большой. Максимум — 10 МБ.")
    mime = file.content_type or "application/octet-stream"
    if mime not in _INCIDENT_ATTACHMENT_MIMES and not mime.startswith("image/"):
        raise AppError("Такой формат файла не подходит. Используйте PDF, Word, Excel или изображение.")
    storage = LocalFileStorage()
    suffix = ".bin"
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
    att = IncidentAttachmentModel(
        case_id=case_id,
        file_id=file_row.id,
        caption=caption.strip(),
    )
    session.add(att)
    await session.commit()
    await session.refresh(att)
    return {
        "id": str(att.id),
        "file_id": str(att.file_id),
        "caption": att.caption,
        "download_path": f"/api/v1/orgs/{org_id}/files/{file_row.id}",
    }


@router.get("/orgs/{org_id}/incidents/analytics/summary")
async def incidents_analytics(
    org_id: UUID,
    session: AsyncSession = Depends(get_session),
    ctx: OrgAccessContext = Depends(require_org_access),
    _=Depends(require_module("M13")),
):
    r = await session.execute(
        select(
            IncidentCaseModel.case_kind, IncidentCaseModel.severity, IncidentCaseModel.incident_date
        ).where(
            IncidentCaseModel.organization_id == org_id,
            IncidentCaseModel.owner_user_id == ctx.user_id,
        )
    )
    rows = r.all()
    by_severity: dict[str, int] = {}
    by_kind: dict[str, int] = {}
    accident_dates: list[tuple[str, datetime | None]] = []
    today = datetime.now(UTC).replace(tzinfo=None)
    for kind, severity, idate in rows:
        by_kind[kind] = by_kind.get(kind, 0) + 1
        by_severity[severity] = by_severity.get(severity, 0) + 1
        dt = datetime.combine(idate, datetime.min.time()) if idate else None
        accident_dates.append((kind, dt))
    return {
        "by_kind": by_kind,
        "by_severity": by_severity,
        "days_without_accident": days_without_accident(accident_dates, today=today),
    }


async def _stages_for_case(session: AsyncSession, case_id: UUID) -> list[dict]:
    r = await session.execute(
        select(IncidentStageModel)
        .where(IncidentStageModel.case_id == case_id)
        .order_by(IncidentStageModel.sort_order)
    )
    return [
        {
            "stage_key": s.stage_key,
            "title": s.title,
            "due_at": s.due_at.isoformat() if s.due_at else None,
            "completed_at": s.completed_at.isoformat() if s.completed_at else None,
        }
        for s in r.scalars()
    ]


async def _incident_export_context(
    session: AsyncSession,
    *,
    org_id: UUID,
    case: IncidentCaseModel,
) -> dict:
    stages = await _stages_for_case(session, case.id)
    return {
        "title": f"Происшествие: {case.title}",
        "organization_id": str(org_id),
        "case_id": str(case.id),
        "case_kind": case.case_kind,
        "severity": case.severity,
        "incident_date": case.incident_date.isoformat() if case.incident_date else None,
        "workflow_status": case.workflow_status,
        "stages": stages,
    }


@router.post("/orgs/{org_id}/incidents/{case_id}/documents/word")
async def incident_word(
    org_id: UUID,
    case_id: UUID,
    session: AsyncSession = Depends(get_session),
    ctx: OrgAccessContext = Depends(require_org_access),
    _=Depends(require_module("M13")),
):
    case = await _require_case(session, org_id=org_id, case_id=case_id, owner_user_id=ctx.user_id)
    template_code = "incidents.incident_word"
    context = await _incident_export_context(session, org_id=org_id, case=case)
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


@router.post("/orgs/{org_id}/incidents/{case_id}/documents/excel")
async def incident_excel(
    org_id: UUID,
    case_id: UUID,
    session: AsyncSession = Depends(get_session),
    ctx: OrgAccessContext = Depends(require_org_access),
    _=Depends(require_module("M13")),
):
    case = await _require_case(session, org_id=org_id, case_id=case_id, owner_user_id=ctx.user_id)
    template_code = "incidents.incident_xlsx"
    context = await _incident_export_context(session, org_id=org_id, case=case)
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


@router.post("/orgs/{org_id}/incidents", status_code=201)
async def create_incident_enriched(
    org_id: UUID,
    body: IncidentCreateBody,
    session: AsyncSession = Depends(get_session),
    ctx: OrgAccessContext = Depends(require_org_access),
    _=Depends(require_module("M13")),
):
    if body.case_kind not in CASE_KINDS:
        raise AppError(f"Недопустимый case_kind: {body.case_kind}")
    if body.severity not in SEVERITIES:
        raise AppError(f"Недопустимая severity: {body.severity}")
    row = IncidentCaseModel(
        organization_id=org_id,
        owner_user_id=ctx.user_id,
        title=body.title,
        status=body.status,
        payload=body.payload,
        case_kind=body.case_kind,
        incident_date=body.incident_date,
        severity=body.severity,
    )
    if body.incident_date:
        base_dt = datetime.combine(body.incident_date, datetime.min.time())
        row.investigation_due_at = investigation_deadline(base_dt, extensions=0)
    session.add(row)
    await session.flush()
    await _seed_stages(session, row)
    await session.commit()
    await session.refresh(row)
    await publish_domain_event(
        QUEUE_INCIDENT_CREATED,
        IncidentCreatedEvent(
            organization_id=org_id,
            case_id=row.id,
            owner_user_id=ctx.user_id,
            case_kind=row.case_kind,
            severity=row.severity,
            incident_date=row.incident_date,
        ).to_payload(),
    )
    return _case_json(row)
