from __future__ import annotations

from datetime import UTC, date, datetime
from typing import Any
from uuid import UUID

from fastapi import APIRouter, Depends, Query
from pydantic import BaseModel, Field
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from common.exceptions.errors import AppError, NotFoundError
from domains.ot.infrastructure.persistence.file_access import FileAccessService
from domains.ot.infrastructure.models import (
    AuditInspectionModel,
    PrescriptionRoundModel,
    PrescriptionViolationModel,
)
from domain.prescriptions.round_logic import (
    can_close_round,
    round_workflow_status,
    violation_is_overdue,
)
from infrastructure.document_generation.task_enqueue import enqueue_render_document
from infrastructure.postgres.session import get_session
from presentation.v1.dependencies.module_access import require_module
from presentation.v1.dependencies.org_access import OrgAccessContext, require_org_access

router = APIRouter(tags=["prescriptions"])

PRESCRIPTION_STAGES = frozenset({"I", "II", "III", "specialist"})
ROUND_STATUSES = frozenset({"open", "prescription_issued", "closed"})


class PrescriptionRoundBody(BaseModel):
    title: str = Field(min_length=1, max_length=512)
    status: str = Field(default="open", max_length=64)
    stage: str = Field(default="I", max_length=16)
    audit_inspection_id: UUID | None = None
    payload: dict = Field(default_factory=dict)


class PrescriptionRoundPatchBody(BaseModel):
    title: str | None = Field(default=None, max_length=512)
    status: str | None = Field(default=None, max_length=64)
    stage: str | None = Field(default=None, max_length=16)
    audit_inspection_id: UUID | None = None
    payload: dict | None = None


class ViolationBody(BaseModel):
    checklist_item_id: UUID | None = None
    responsible_employee_id: UUID | None = None
    department_name: str = ""
    measure: str = ""
    due_date: date | None = None


class ViolationPatchBody(BaseModel):
    checklist_item_id: UUID | None = None
    responsible_employee_id: UUID | None = None
    department_name: str | None = None
    measure: str | None = None
    due_date: date | None = None
    remediated: bool | None = None


def _today() -> date:
    return datetime.now(UTC).date()


def _violation_pairs(
    rows: list[PrescriptionViolationModel],
) -> list[tuple[date | None, datetime | None]]:
    return [(v.due_date, v.remediated_at) for v in rows]


def _violation_json(row: PrescriptionViolationModel, *, today: date) -> dict[str, Any]:
    overdue = violation_is_overdue(
        due_date=row.due_date, remediated_at=row.remediated_at, today=today
    )
    return {
        "id": str(row.id),
        "checklist_item_id": str(row.checklist_item_id) if row.checklist_item_id else None,
        "responsible_employee_id": (
            str(row.responsible_employee_id) if row.responsible_employee_id else None
        ),
        "department_name": row.department_name,
        "measure": row.measure,
        "due_date": row.due_date.isoformat() if row.due_date else None,
        "remediated_at": row.remediated_at.isoformat() if row.remediated_at else None,
        "overdue": overdue,
    }


def _round_json(
    row: PrescriptionRoundModel,
    violations: list[PrescriptionViolationModel],
    *,
    today: date,
) -> dict[str, Any]:
    workflow = round_workflow_status(
        round_status=row.status,
        violations=_violation_pairs(violations),
        today=today,
    )
    return {
        "id": str(row.id),
        "title": row.title,
        "status": row.status,
        "stage": row.stage,
        "audit_inspection_id": str(row.audit_inspection_id) if row.audit_inspection_id else None,
        "payload": row.payload,
        "workflow_status": workflow,
        "has_overdue_violations": workflow == "overdue",
        "violations": [_violation_json(v, today=today) for v in violations],
    }


async def _require_round(
    session: AsyncSession,
    *,
    org_id: UUID,
    round_id: UUID,
    owner_user_id: UUID,
) -> PrescriptionRoundModel:
    r = await session.execute(
        select(PrescriptionRoundModel).where(
            PrescriptionRoundModel.id == round_id,
            PrescriptionRoundModel.organization_id == org_id,
            PrescriptionRoundModel.owner_user_id == owner_user_id,
        )
    )
    row = r.scalar_one_or_none()
    if not row:
        raise NotFoundError("Обход не найден")
    return row


async def _violations_for_round(
    session: AsyncSession, round_id: UUID
) -> list[PrescriptionViolationModel]:
    r = await session.execute(
        select(PrescriptionViolationModel)
        .where(PrescriptionViolationModel.round_id == round_id)
        .order_by(PrescriptionViolationModel.created_at)
    )
    return list(r.scalars().all())


async def _validate_audit_link(
    session: AsyncSession,
    *,
    org_id: UUID,
    owner_user_id: UUID,
    audit_inspection_id: UUID | None,
) -> None:
    if audit_inspection_id is None:
        return
    r = await session.execute(
        select(AuditInspectionModel).where(
            AuditInspectionModel.id == audit_inspection_id,
            AuditInspectionModel.organization_id == org_id,
            AuditInspectionModel.owner_user_id == owner_user_id,
        )
    )
    if not r.scalar_one_or_none():
        raise AppError("Проверка аудита не найдена в этой организации")


@router.patch("/orgs/{org_id}/prescriptions/{round_id}")
async def patch_prescription_round(
    org_id: UUID,
    round_id: UUID,
    body: PrescriptionRoundPatchBody,
    session: AsyncSession = Depends(get_session),
    ctx: OrgAccessContext = Depends(require_org_access),
    _=Depends(require_module("M02")),
):
    row = await _require_round(session, org_id=org_id, round_id=round_id, owner_user_id=ctx.user_id)
    if row.status == "closed" and body.status not in (None, "closed"):
        raise AppError("Закрытый обход нельзя перевести в другой статус без согласования (У)")
    if body.stage is not None and body.stage not in PRESCRIPTION_STAGES:
        raise AppError(f"Недопустимая ступень обхода: {body.stage}")
    if body.status is not None and body.status not in ROUND_STATUSES:
        raise AppError(f"Недопустимый статус обхода: {body.status}")
    if body.status == "closed":
        violations = await _violations_for_round(session, round_id)
        if violations and not can_close_round(_violation_pairs(violations)):
            raise AppError("Нельзя закрыть обход: не все нарушения устранены")
    if body.audit_inspection_id is not None:
        await _validate_audit_link(
            session,
            org_id=org_id,
            owner_user_id=ctx.user_id,
            audit_inspection_id=body.audit_inspection_id,
        )
    if body.title is not None:
        row.title = body.title
    if body.status is not None:
        row.status = body.status
    if body.stage is not None:
        row.stage = body.stage
    if body.audit_inspection_id is not None:
        row.audit_inspection_id = body.audit_inspection_id
    if body.payload is not None:
        row.payload = body.payload
    await session.commit()
    await session.refresh(row)
    violations = await _violations_for_round(session, round_id)
    return _round_json(row, violations, today=_today())


@router.get("/orgs/{org_id}/prescriptions/{round_id}/violations")
async def list_violations(
    org_id: UUID,
    round_id: UUID,
    session: AsyncSession = Depends(get_session),
    ctx: OrgAccessContext = Depends(require_org_access),
    _=Depends(require_module("M02")),
):
    await _require_round(session, org_id=org_id, round_id=round_id, owner_user_id=ctx.user_id)
    violations = await _violations_for_round(session, round_id)
    today = _today()
    return [_violation_json(v, today=today) for v in violations]


@router.post("/orgs/{org_id}/prescriptions/{round_id}/violations", status_code=201)
async def create_violation(
    org_id: UUID,
    round_id: UUID,
    body: ViolationBody,
    session: AsyncSession = Depends(get_session),
    ctx: OrgAccessContext = Depends(require_org_access),
    _=Depends(require_module("M02")),
):
    await _require_round(session, org_id=org_id, round_id=round_id, owner_user_id=ctx.user_id)
    violation = PrescriptionViolationModel(
        round_id=round_id,
        checklist_item_id=body.checklist_item_id,
        responsible_employee_id=body.responsible_employee_id,
        department_name=body.department_name,
        measure=body.measure,
        due_date=body.due_date,
    )
    session.add(violation)
    await session.commit()
    await session.refresh(violation)
    return _violation_json(violation, today=_today())


@router.patch("/orgs/{org_id}/prescriptions/{round_id}/violations/{violation_id}")
async def patch_violation(
    org_id: UUID,
    round_id: UUID,
    violation_id: UUID,
    body: ViolationPatchBody,
    session: AsyncSession = Depends(get_session),
    ctx: OrgAccessContext = Depends(require_org_access),
    _=Depends(require_module("M02")),
):
    await _require_round(session, org_id=org_id, round_id=round_id, owner_user_id=ctx.user_id)
    r = await session.execute(
        select(PrescriptionViolationModel).where(
            PrescriptionViolationModel.id == violation_id,
            PrescriptionViolationModel.round_id == round_id,
        )
    )
    violation = r.scalar_one_or_none()
    if not violation:
        raise NotFoundError("Нарушение не найдено")
    if body.checklist_item_id is not None:
        violation.checklist_item_id = body.checklist_item_id
    if body.responsible_employee_id is not None:
        violation.responsible_employee_id = body.responsible_employee_id
    if body.department_name is not None:
        violation.department_name = body.department_name
    if body.measure is not None:
        violation.measure = body.measure
    if body.due_date is not None:
        violation.due_date = body.due_date
    if body.remediated is True:
        violation.remediated_at = datetime.now(UTC).replace(tzinfo=None)
    elif body.remediated is False:
        violation.remediated_at = None
    await session.commit()
    await session.refresh(violation)
    return _violation_json(violation, today=_today())


@router.post("/orgs/{org_id}/prescriptions/{round_id}/documents/word")
async def prescription_word(
    org_id: UUID,
    round_id: UUID,
    async_job: bool = Query(False, alias="async"),
    session: AsyncSession = Depends(get_session),
    ctx: OrgAccessContext = Depends(require_org_access),
    _=Depends(require_module("M02")),
):
    row = await _require_round(session, org_id=org_id, round_id=round_id, owner_user_id=ctx.user_id)
    violations = await _violations_for_round(session, round_id)
    today = _today()
    context = {
        "title": f"Предписание № {str(row.id)[:8]}",
        "organization_id": str(org_id),
        "round_id": str(row.id),
        "stage": row.stage,
        "status": row.status,
        "paragraphs": [
            f"Организация: {org_id}",
            f"Ступень обхода: {row.stage}",
            f"Статус: {row.status}",
        ],
        "violations": [_violation_json(v, today=today) for v in violations],
    }
    template_code = "prescriptions.prescription_word"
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
        "template_code": template_code,
        "file_id": str(file_ref.id),
        "size_bytes": file_ref.size_bytes,
        "mime_type": file_ref.mime_type,
        "download_path": f"/api/v1/orgs/{org_id}/files/{file_ref.id}",
    }


@router.post("/orgs/{org_id}/prescriptions/{round_id}/documents/excel")
async def prescription_excel(
    org_id: UUID,
    round_id: UUID,
    session: AsyncSession = Depends(get_session),
    ctx: OrgAccessContext = Depends(require_org_access),
    _=Depends(require_module("M02")),
):
    """Заглушка Excel по нарушениям обхода (сохранение в files)."""
    row = await _require_round(session, org_id=org_id, round_id=round_id, owner_user_id=ctx.user_id)
    violations = await _violations_for_round(session, round_id)
    today = _today()
    context = {
        "title": f"Предписание № {str(row.id)[:8]} (сводка Excel)",
        "organization_id": str(org_id),
        "round_id": str(row.id),
        "violations": [_violation_json(v, today=today) for v in violations],
    }
    template_code = "prescriptions.prescription_xlsx"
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
