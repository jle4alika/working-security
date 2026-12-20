from __future__ import annotations

from datetime import date
from uuid import UUID

from fastapi import APIRouter, Depends
from pydantic import BaseModel, Field
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from common.domain.events import WorkPermitIssuedEvent
from common.exceptions.errors import AppError, NotFoundError
from infrastructure.events.domain_publisher import publish_domain_event
from infrastructure.rabbitmq.queue_names import QUEUE_WORK_PERMIT_ISSUED
from domains.ot.infrastructure.models import (
    EmployeeModel,
    WorkPermitModel,
    WorkPermitParticipantModel,
)
from domain.work_permits.permit_workflow import (
    TEMPLATE_KINDS,
    WORKFLOW_STATUSES,
    can_transition,
)
from domain.work_permits.validation import validate_permit_issue
from domains.ot.infrastructure.persistence.file_access import FileAccessService
from infrastructure.postgres.session import get_session
from presentation.v1.dependencies.module_access import require_module
from presentation.v1.dependencies.org_access import OrgAccessContext, require_org_access

router = APIRouter(tags=["work_permits"])


class PermitCreateBody(BaseModel):
    title: str = Field(min_length=1, max_length=512)
    status: str = Field(default="active", max_length=64)
    template_kind: str = Field(default="general", max_length=32)
    valid_from: date | None = None
    valid_until: date | None = None
    copy_of_permit_id: UUID | None = None
    payload: dict = Field(default_factory=dict)


class PermitPatchBody(BaseModel):
    title: str | None = Field(default=None, max_length=512)
    status: str | None = Field(default=None, max_length=64)
    template_kind: str | None = Field(default=None, max_length=32)
    workflow_status: str | None = Field(default=None, max_length=32)
    valid_from: date | None = None
    valid_until: date | None = None
    payload: dict | None = None


class ParticipantBody(BaseModel):
    employee_id: UUID
    role: str = Field(default="executor", max_length=32)
    training_ok: bool | None = None
    medical_ok: bool | None = None
    ppe_ok: bool | None = None


def _permit_json(row: WorkPermitModel) -> dict:
    return {
        "id": str(row.id),
        "title": row.title,
        "status": row.status,
        "template_kind": row.template_kind,
        "workflow_status": row.workflow_status,
        "valid_from": row.valid_from.isoformat() if row.valid_from else None,
        "valid_until": row.valid_until.isoformat() if row.valid_until else None,
        "copy_of_permit_id": str(row.copy_of_permit_id) if row.copy_of_permit_id else None,
        "payload": row.payload,
    }


async def _require_permit(
    session: AsyncSession,
    *,
    org_id: UUID,
    permit_id: UUID,
    owner_user_id: UUID,
) -> WorkPermitModel:
    r = await session.execute(
        select(WorkPermitModel).where(
            WorkPermitModel.id == permit_id,
            WorkPermitModel.organization_id == org_id,
            WorkPermitModel.owner_user_id == owner_user_id,
        )
    )
    row = r.scalar_one_or_none()
    if not row:
        raise NotFoundError("Наряд не найден")
    return row


async def _participants_for_permit(
    session: AsyncSession, permit_id: UUID
) -> list[WorkPermitParticipantModel]:
    r = await session.execute(
        select(WorkPermitParticipantModel).where(WorkPermitParticipantModel.permit_id == permit_id)
    )
    return list(r.scalars())


async def _permit_export_context(
    session: AsyncSession, *, org_id: UUID, permit: WorkPermitModel
) -> dict:
    participants = await _participants_for_permit(session, permit.id)
    employee_ids = {p.employee_id for p in participants}
    names: dict[UUID, str] = {}
    if employee_ids:
        r = await session.execute(
            select(EmployeeModel).where(
                EmployeeModel.id.in_(employee_ids),
                EmployeeModel.organization_id == org_id,
            )
        )
        names = {e.id: e.full_name for e in r.scalars().all()}
    participant_rows = [
        {
            "employee_id": str(p.employee_id),
            "full_name": names.get(p.employee_id, ""),
            "role": p.role,
            "training_ok": p.training_ok,
            "medical_ok": p.medical_ok,
            "ppe_ok": p.ppe_ok,
        }
        for p in participants
    ]
    return {
        "title": f"Наряд-допуск: {permit.title}",
        "organization_id": str(org_id),
        "permit_id": str(permit.id),
        "template_kind": permit.template_kind,
        "workflow_status": permit.workflow_status,
        "valid_from": permit.valid_from.isoformat() if permit.valid_from else None,
        "valid_until": permit.valid_until.isoformat() if permit.valid_until else None,
        "participants": participant_rows,
    }


@router.post("/orgs/{org_id}/work_permits", status_code=201)
async def create_work_permit(
    org_id: UUID,
    body: PermitCreateBody,
    session: AsyncSession = Depends(get_session),
    ctx: OrgAccessContext = Depends(require_org_access),
    _=Depends(require_module("M14")),
):
    if body.template_kind not in TEMPLATE_KINDS:
        raise AppError(f"Недопустимый template_kind: {body.template_kind}")
    row = WorkPermitModel(
        organization_id=org_id,
        owner_user_id=ctx.user_id,
        title=body.title,
        status=body.status,
        payload=body.payload,
        template_kind=body.template_kind,
        valid_from=body.valid_from,
        valid_until=body.valid_until,
        copy_of_permit_id=body.copy_of_permit_id,
    )
    session.add(row)
    await session.commit()
    await session.refresh(row)
    return _permit_json(row)


@router.patch("/orgs/{org_id}/work_permits/{permit_id}")
async def patch_work_permit(
    org_id: UUID,
    permit_id: UUID,
    body: PermitPatchBody,
    session: AsyncSession = Depends(get_session),
    ctx: OrgAccessContext = Depends(require_org_access),
    _=Depends(require_module("M14")),
):
    row = await _require_permit(
        session, org_id=org_id, permit_id=permit_id, owner_user_id=ctx.user_id
    )
    if row.workflow_status in ("closed", "void"):
        raise AppError("Наряд закрыт или аннулирован")
    if body.template_kind is not None and body.template_kind not in TEMPLATE_KINDS:
        raise AppError(f"Недопустимый template_kind: {body.template_kind}")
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
    if body.template_kind is not None:
        row.template_kind = body.template_kind
    if body.workflow_status is not None:
        row.workflow_status = body.workflow_status
    if body.valid_from is not None:
        row.valid_from = body.valid_from
    if body.valid_until is not None:
        row.valid_until = body.valid_until
    if body.payload is not None:
        row.payload = body.payload
    await session.commit()
    await session.refresh(row)
    return _permit_json(row)


@router.post("/orgs/{org_id}/work_permits/{permit_id}/participants", status_code=201)
async def add_permit_participant(
    org_id: UUID,
    permit_id: UUID,
    body: ParticipantBody,
    session: AsyncSession = Depends(get_session),
    ctx: OrgAccessContext = Depends(require_org_access),
    _=Depends(require_module("M14")),
):
    await _require_permit(session, org_id=org_id, permit_id=permit_id, owner_user_id=ctx.user_id)
    emp = (
        await session.execute(
            select(EmployeeModel).where(
                EmployeeModel.id == body.employee_id,
                EmployeeModel.organization_id == org_id,
            )
        )
    ).scalar_one_or_none()
    if not emp:
        raise NotFoundError("Сотрудник не найден")
    part = WorkPermitParticipantModel(
        permit_id=permit_id,
        employee_id=body.employee_id,
        role=body.role,
        training_ok=body.training_ok,
        medical_ok=body.medical_ok,
        ppe_ok=body.ppe_ok,
    )
    session.add(part)
    await session.commit()
    await session.refresh(part)
    return {
        "id": str(part.id),
        "employee_id": str(part.employee_id),
        "role": part.role,
        "training_ok": part.training_ok,
        "medical_ok": part.medical_ok,
        "ppe_ok": part.ppe_ok,
    }


@router.get("/orgs/{org_id}/work_permits/{permit_id}/validation-preview")
async def permit_validation_preview(
    org_id: UUID,
    permit_id: UUID,
    session: AsyncSession = Depends(get_session),
    ctx: OrgAccessContext = Depends(require_org_access),
    _=Depends(require_module("M14")),
):
    row = await _require_permit(
        session, org_id=org_id, permit_id=permit_id, owner_user_id=ctx.user_id
    )
    parts = await _participants_for_permit(session, permit_id)
    tuples = [(str(p.employee_id), p.role, p.training_ok, p.medical_ok, p.ppe_ok) for p in parts]
    result = validate_permit_issue(
        workflow_status=row.workflow_status,
        valid_from=row.valid_from,
        valid_until=row.valid_until,
        participants=tuples,
    )
    return {
        "ready": result.ready,
        "blockers": result.blockers,
        "participants": [
            {"employee_id": p.employee_id, "role": p.role, "blockers": p.blockers}
            for p in result.participants
        ],
    }


async def _transition_permit(
    session: AsyncSession,
    row: WorkPermitModel,
    target: str,
) -> WorkPermitModel:
    if not can_transition(row.workflow_status, target):
        raise AppError(f"Переход {row.workflow_status} → {target} недопустим")
    row.workflow_status = target
    await session.commit()
    await session.refresh(row)
    return row


@router.post("/orgs/{org_id}/work_permits/{permit_id}/issue")
async def issue_permit(
    org_id: UUID,
    permit_id: UUID,
    session: AsyncSession = Depends(get_session),
    ctx: OrgAccessContext = Depends(require_org_access),
    _=Depends(require_module("M14")),
):
    row = await _require_permit(
        session, org_id=org_id, permit_id=permit_id, owner_user_id=ctx.user_id
    )
    parts = await _participants_for_permit(session, permit_id)
    preview = validate_permit_issue(
        workflow_status=row.workflow_status,
        valid_from=row.valid_from,
        valid_until=row.valid_until,
        participants=[
            (str(p.employee_id), p.role, p.training_ok, p.medical_ok, p.ppe_ok) for p in parts
        ],
    )
    if not preview.ready:
        raise AppError("; ".join(preview.blockers))
    row = await _transition_permit(session, row, "issued")
    await publish_domain_event(
        QUEUE_WORK_PERMIT_ISSUED,
        WorkPermitIssuedEvent(
            organization_id=org_id,
            permit_id=row.id,
            owner_user_id=ctx.user_id,
            valid_from=row.valid_from,
            valid_until=row.valid_until,
        ).to_payload(),
    )
    return _permit_json(row)


@router.post("/orgs/{org_id}/work_permits/{permit_id}/daily-check")
async def daily_check_permit(
    org_id: UUID,
    permit_id: UUID,
    session: AsyncSession = Depends(get_session),
    ctx: OrgAccessContext = Depends(require_org_access),
    _=Depends(require_module("M14")),
):
    row = await _require_permit(
        session, org_id=org_id, permit_id=permit_id, owner_user_id=ctx.user_id
    )
    row = await _transition_permit(session, row, "daily")
    return _permit_json(row)


@router.post("/orgs/{org_id}/work_permits/{permit_id}/extend")
async def extend_permit(
    org_id: UUID,
    permit_id: UUID,
    session: AsyncSession = Depends(get_session),
    ctx: OrgAccessContext = Depends(require_org_access),
    _=Depends(require_module("M14")),
):
    row = await _require_permit(
        session, org_id=org_id, permit_id=permit_id, owner_user_id=ctx.user_id
    )
    row = await _transition_permit(session, row, "extended")
    return _permit_json(row)


@router.post("/orgs/{org_id}/work_permits/{permit_id}/close")
async def close_permit(
    org_id: UUID,
    permit_id: UUID,
    session: AsyncSession = Depends(get_session),
    ctx: OrgAccessContext = Depends(require_org_access),
    _=Depends(require_module("M14")),
):
    row = await _require_permit(
        session, org_id=org_id, permit_id=permit_id, owner_user_id=ctx.user_id
    )
    row = await _transition_permit(session, row, "closed")
    return _permit_json(row)


@router.post("/orgs/{org_id}/work_permits/{permit_id}/void")
async def void_permit(
    org_id: UUID,
    permit_id: UUID,
    session: AsyncSession = Depends(get_session),
    ctx: OrgAccessContext = Depends(require_org_access),
    _=Depends(require_module("M14")),
):
    row = await _require_permit(
        session, org_id=org_id, permit_id=permit_id, owner_user_id=ctx.user_id
    )
    row = await _transition_permit(session, row, "void")
    return _permit_json(row)


@router.post("/orgs/{org_id}/work_permits/{permit_id}/documents/word")
async def work_permit_word(
    org_id: UUID,
    permit_id: UUID,
    session: AsyncSession = Depends(get_session),
    ctx: OrgAccessContext = Depends(require_org_access),
    _=Depends(require_module("M14")),
):
    permit = await _require_permit(
        session, org_id=org_id, permit_id=permit_id, owner_user_id=ctx.user_id
    )
    template_code = "work_permits.permit_word"
    context = await _permit_export_context(session, org_id=org_id, permit=permit)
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


@router.post("/orgs/{org_id}/work_permits/{permit_id}/documents/excel")
async def work_permit_excel(
    org_id: UUID,
    permit_id: UUID,
    session: AsyncSession = Depends(get_session),
    ctx: OrgAccessContext = Depends(require_org_access),
    _=Depends(require_module("M14")),
):
    permit = await _require_permit(
        session, org_id=org_id, permit_id=permit_id, owner_user_id=ctx.user_id
    )
    template_code = "work_permits.permit_xlsx"
    context = await _permit_export_context(session, org_id=org_id, permit=permit)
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
