"""Автогенерируемые CRUD-роутеры модулей (scripts/scaffold_product.py)."""

from __future__ import annotations
from uuid import UUID, uuid4
from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from pydantic import BaseModel, Field
from common.exceptions.errors import NotFoundError
from infrastructure.postgres.session import get_session
from datetime import UTC, date, datetime

from domains.ot.infrastructure import models as m
from domain.prescriptions.round_logic import round_workflow_status
from presentation.v1.dependencies.org_access import require_org_access
from presentation.v1.dependencies.module_access import require_module

router = APIRouter(tags=["modules"])


def _prescription_today() -> date:
    return datetime.now(UTC).date()


async def _violations_by_round(session, round_ids: list) -> dict:
    if not round_ids:
        return {}
    from sqlalchemy import select

    r = await session.execute(
        select(m.PrescriptionViolationModel).where(
            m.PrescriptionViolationModel.round_id.in_(round_ids)
        )
    )
    grouped: dict = {}
    for v in r.scalars().all():
        grouped.setdefault(v.round_id, []).append(v)
    return grouped


def _prescription_round_json(row, violations, *, today: date) -> dict:
    pairs = [(v.due_date, v.remediated_at) for v in violations]
    workflow = round_workflow_status(round_status=row.status, violations=pairs, today=today)
    return {
        "id": str(row.id),
        "title": row.title,
        "status": row.status,
        "stage": getattr(row, "stage", "I"),
        "audit_inspection_id": str(row.audit_inspection_id) if row.audit_inspection_id else None,
        "payload": row.payload,
        "workflow_status": workflow,
        "has_overdue_violations": workflow == "overdue",
    }


def _instruction_json(row) -> dict:
    return {
        "id": str(row.id),
        "title": row.title,
        "status": row.status,
        "workflow_status": getattr(row, "workflow_status", "draft"),
        "published_at": (
            row.published_at.isoformat() if getattr(row, "published_at", None) else None
        ),
        "review_due_date": (
            row.review_due_date.isoformat() if getattr(row, "review_due_date", None) else None
        ),
        "payload": row.payload,
    }


def _curriculum_json(row) -> dict:
    from domain.curricula.program_rules import approval_blockers

    blockers = approval_blockers(
        program_type=getattr(row, "program_type", ""),
        total_hours=getattr(row, "total_hours", 0),
        practice_percent=getattr(row, "practice_percent", 0),
    )
    return {
        "id": str(row.id),
        "title": row.title,
        "status": row.status,
        "program_type": getattr(row, "program_type", ""),
        "workflow_status": getattr(row, "workflow_status", "draft"),
        "total_hours": getattr(row, "total_hours", 0),
        "practice_percent": getattr(row, "practice_percent", 0),
        "approval_blockers": blockers,
        "payload": row.payload,
    }


def _timesheet_month_json(row) -> dict:
    return {
        "id": str(row.id),
        "title": row.title,
        "status": row.status,
        "year": getattr(row, "year", None),
        "month": getattr(row, "month", None),
        "payload": row.payload,
    }


def _medical_campaign_json(row) -> dict:
    return {
        "id": str(row.id),
        "title": row.title,
        "status": row.status,
        "campaign_year": getattr(row, "campaign_year", None),
        "campaign_kind": getattr(row, "campaign_kind", "periodic"),
        "workflow_status": getattr(row, "workflow_status", "draft"),
        "payload": row.payload,
    }


def _vaccination_event_json(row) -> dict:
    from domain.vaccination.vaccination_logic import effective_record_status

    effective = effective_record_status(
        record_status=getattr(row, "record_status", "due"),
        next_due_date=getattr(row, "next_due_date", None),
    )
    return {
        "id": str(row.id),
        "title": row.title,
        "status": row.status,
        "employee_id": str(row.employee_id) if getattr(row, "employee_id", None) else None,
        "vaccine_code": getattr(row, "vaccine_code", ""),
        "event_date": row.event_date.isoformat() if getattr(row, "event_date", None) else None,
        "record_status": getattr(row, "record_status", "due"),
        "effective_record_status": effective,
        "next_due_date": (
            row.next_due_date.isoformat() if getattr(row, "next_due_date", None) else None
        ),
        "dose_number": getattr(row, "dose_number", None),
        "schedule_year": getattr(row, "schedule_year", None),
        "payload": row.payload,
    }


def _risk_card_json(row) -> dict:
    from domain.risk_assessment.risk_scale import (
        DEFAULT_RISK_THRESHOLDS,
        risk_level_for_score,
        risk_score,
    )

    severity = getattr(row, "severity", 1)
    probability = getattr(row, "probability", 1)
    score = risk_score(severity, probability)
    level = risk_level_for_score(score, DEFAULT_RISK_THRESHOLDS)
    return {
        "id": str(row.id),
        "title": row.title,
        "status": row.status,
        "position_title": getattr(row, "position_title", ""),
        "hazard_code": getattr(row, "hazard_code", ""),
        "severity": severity,
        "probability": probability,
        "risk_score": score,
        "risk_level": level,
        "control_measures": getattr(row, "control_measures", []),
        "payload": row.payload,
    }


def _sout_workplace_json(row) -> dict:
    return {
        "id": str(row.id),
        "title": row.title,
        "status": row.status,
        "workplace_number": getattr(row, "workplace_number", ""),
        "factor_group": getattr(row, "factor_group", None),
        "assessment_class": getattr(row, "assessment_class", None),
        "employee_id": str(row.employee_id) if getattr(row, "employee_id", None) else None,
        "payload": row.payload,
    }


def _ppe_issue_json(row) -> dict:
    from domain.ppe.ppe_rules import is_replacement_overdue

    return {
        "id": str(row.id),
        "title": row.title,
        "status": row.status,
        "employee_id": str(row.employee_id) if getattr(row, "employee_id", None) else None,
        "etn_profession_code": getattr(row, "etn_profession_code", ""),
        "ppe_norm_code": getattr(row, "ppe_norm_code", ""),
        "issue_date": row.issue_date.isoformat() if getattr(row, "issue_date", None) else None,
        "wear_days": getattr(row, "wear_days", 0),
        "replacement_due_date": (
            row.replacement_due_date.isoformat()
            if getattr(row, "replacement_due_date", None)
            else None
        ),
        "replacement_overdue": is_replacement_overdue(getattr(row, "replacement_due_date", None)),
        "payload": row.payload,
    }


class ModuleItemBody(BaseModel):
    title: str = Field(min_length=1, max_length=512)
    status: str = Field(default="active", max_length=64)
    payload: dict = Field(default_factory=dict)


@router.get("/orgs/{org_id}/audit")
async def list_audit(
    org_id: UUID,
    session: AsyncSession = Depends(get_session),
    ctx=Depends(require_org_access),
    __=Depends(require_module("M01")),
):
    r = await session.execute(
        select(m.AuditInspectionModel).where(
            m.AuditInspectionModel.organization_id == org_id,
            m.AuditInspectionModel.owner_user_id == ctx.user_id,
        )
    )
    return [
        {"id": str(x.id), "title": x.title, "status": x.status, "payload": x.payload}
        for x in r.scalars()
    ]


@router.get("/orgs/{org_id}/audit/{item_id}")
async def get_audit(
    org_id: UUID,
    item_id: UUID,
    session: AsyncSession = Depends(get_session),
    ctx=Depends(require_org_access),
    __=Depends(require_module("M01")),
):
    r = await session.execute(
        select(m.AuditInspectionModel).where(
            m.AuditInspectionModel.id == item_id,
            m.AuditInspectionModel.organization_id == org_id,
            m.AuditInspectionModel.owner_user_id == ctx.user_id,
        )
    )
    row = r.scalar_one_or_none()
    if not row:
        raise NotFoundError("Запись не найдена")
    return {"id": str(row.id), "title": row.title, "status": row.status, "payload": row.payload}


@router.post("/orgs/{org_id}/audit", status_code=201)
async def create_audit(
    org_id: UUID,
    body: ModuleItemBody,
    session: AsyncSession = Depends(get_session),
    ctx=Depends(require_org_access),
    __=Depends(require_module("M01")),
):
    row = m.AuditInspectionModel(
        organization_id=org_id,
        owner_user_id=ctx.user_id,
        title=body.title,
        status=body.status,
        payload=body.payload,
    )
    session.add(row)
    await session.commit()
    await session.refresh(row)
    return {"id": str(row.id), "title": row.title, "status": row.status, "payload": row.payload}


@router.get("/orgs/{org_id}/prescriptions")
async def list_prescriptions(
    org_id: UUID,
    session: AsyncSession = Depends(get_session),
    ctx=Depends(require_org_access),
    __=Depends(require_module("M02")),
):
    r = await session.execute(
        select(m.PrescriptionRoundModel).where(
            m.PrescriptionRoundModel.organization_id == org_id,
            m.PrescriptionRoundModel.owner_user_id == ctx.user_id,
        )
    )
    rows = list(r.scalars().all())
    today = _prescription_today()
    by_round = await _violations_by_round(session, [x.id for x in rows])
    return [_prescription_round_json(x, by_round.get(x.id, []), today=today) for x in rows]


@router.get("/orgs/{org_id}/prescriptions/{item_id}")
async def get_prescriptions(
    org_id: UUID,
    item_id: UUID,
    session: AsyncSession = Depends(get_session),
    ctx=Depends(require_org_access),
    __=Depends(require_module("M02")),
):
    r = await session.execute(
        select(m.PrescriptionRoundModel).where(
            m.PrescriptionRoundModel.id == item_id,
            m.PrescriptionRoundModel.organization_id == org_id,
            m.PrescriptionRoundModel.owner_user_id == ctx.user_id,
        )
    )
    row = r.scalar_one_or_none()
    if not row:
        raise NotFoundError("Запись не найдена")
    violations = (await _violations_by_round(session, [row.id])).get(row.id, [])
    return _prescription_round_json(row, violations, today=_prescription_today())


@router.post("/orgs/{org_id}/prescriptions", status_code=201)
async def create_prescriptions(
    org_id: UUID,
    body: ModuleItemBody,
    session: AsyncSession = Depends(get_session),
    ctx=Depends(require_org_access),
    __=Depends(require_module("M02")),
):
    payload = dict(body.payload or {})
    stage = str(payload.pop("stage", "I"))[:16]
    audit_raw = payload.pop("audit_inspection_id", None)
    audit_inspection_id = None
    if audit_raw:
        from uuid import UUID as _UUID

        audit_inspection_id = _UUID(str(audit_raw))
    row = m.PrescriptionRoundModel(
        organization_id=org_id,
        owner_user_id=ctx.user_id,
        title=body.title,
        status=body.status if body.status in ("open", "prescription_issued", "closed") else "open",
        stage=stage,
        audit_inspection_id=audit_inspection_id,
        payload=payload,
    )
    session.add(row)
    await session.commit()
    await session.refresh(row)
    return _prescription_round_json(row, [], today=_prescription_today())


@router.get("/orgs/{org_id}/instructions")
async def list_instructions(
    org_id: UUID,
    session: AsyncSession = Depends(get_session),
    ctx=Depends(require_org_access),
    __=Depends(require_module("M03")),
):
    r = await session.execute(
        select(m.InstructionProjectModel).where(
            m.InstructionProjectModel.organization_id == org_id,
            m.InstructionProjectModel.owner_user_id == ctx.user_id,
        )
    )
    return [_instruction_json(x) for x in r.scalars().all()]


@router.get("/orgs/{org_id}/instructions/{item_id}")
async def get_instructions(
    org_id: UUID,
    item_id: UUID,
    session: AsyncSession = Depends(get_session),
    ctx=Depends(require_org_access),
    __=Depends(require_module("M03")),
):
    r = await session.execute(
        select(m.InstructionProjectModel).where(
            m.InstructionProjectModel.id == item_id,
            m.InstructionProjectModel.organization_id == org_id,
            m.InstructionProjectModel.owner_user_id == ctx.user_id,
        )
    )
    row = r.scalar_one_or_none()
    if not row:
        raise NotFoundError("Запись не найдена")
    return _instruction_json(row)


@router.post("/orgs/{org_id}/instructions", status_code=201)
async def create_instructions(
    org_id: UUID,
    body: ModuleItemBody,
    session: AsyncSession = Depends(get_session),
    ctx=Depends(require_org_access),
    __=Depends(require_module("M03")),
):
    row = m.InstructionProjectModel(
        organization_id=org_id,
        owner_user_id=ctx.user_id,
        title=body.title,
        status=body.status,
        payload=body.payload,
    )
    session.add(row)
    await session.commit()
    await session.refresh(row)
    return _instruction_json(row)


@router.get("/orgs/{org_id}/document_pack")
async def list_document_pack(
    org_id: UUID,
    session: AsyncSession = Depends(get_session),
    ctx=Depends(require_org_access),
    __=Depends(require_module("M04")),
):
    r = await session.execute(
        select(m.DocumentPackRunModel).where(
            m.DocumentPackRunModel.organization_id == org_id,
            m.DocumentPackRunModel.owner_user_id == ctx.user_id,
        )
    )
    return [
        {"id": str(x.id), "title": x.title, "status": x.status, "payload": x.payload}
        for x in r.scalars()
    ]


@router.get("/orgs/{org_id}/document_pack/{item_id}")
async def get_document_pack(
    org_id: UUID,
    item_id: UUID,
    session: AsyncSession = Depends(get_session),
    ctx=Depends(require_org_access),
    __=Depends(require_module("M04")),
):
    r = await session.execute(
        select(m.DocumentPackRunModel).where(
            m.DocumentPackRunModel.id == item_id,
            m.DocumentPackRunModel.organization_id == org_id,
            m.DocumentPackRunModel.owner_user_id == ctx.user_id,
        )
    )
    row = r.scalar_one_or_none()
    if not row:
        raise NotFoundError("Запись не найдена")
    return {"id": str(row.id), "title": row.title, "status": row.status, "payload": row.payload}


@router.post("/orgs/{org_id}/document_pack", status_code=201)
async def create_document_pack(
    org_id: UUID,
    body: ModuleItemBody,
    session: AsyncSession = Depends(get_session),
    ctx=Depends(require_org_access),
    __=Depends(require_module("M04")),
):
    row = m.DocumentPackRunModel(
        organization_id=org_id,
        owner_user_id=ctx.user_id,
        title=body.title,
        status=body.status,
        payload=body.payload,
    )
    session.add(row)
    await session.commit()
    await session.refresh(row)
    return {"id": str(row.id), "title": row.title, "status": row.status, "payload": row.payload}


@router.get("/orgs/{org_id}/training")
async def list_training(
    org_id: UUID,
    session: AsyncSession = Depends(get_session),
    ctx=Depends(require_org_access),
    __=Depends(require_module("M05")),
):
    r = await session.execute(
        select(m.TrainingSessionModel).where(
            m.TrainingSessionModel.organization_id == org_id,
            m.TrainingSessionModel.owner_user_id == ctx.user_id,
        )
    )
    return [
        {"id": str(x.id), "title": x.title, "status": x.status, "payload": x.payload}
        for x in r.scalars()
    ]


@router.get("/orgs/{org_id}/training/{item_id}")
async def get_training(
    org_id: UUID,
    item_id: UUID,
    session: AsyncSession = Depends(get_session),
    ctx=Depends(require_org_access),
    __=Depends(require_module("M05")),
):
    r = await session.execute(
        select(m.TrainingSessionModel).where(
            m.TrainingSessionModel.id == item_id,
            m.TrainingSessionModel.organization_id == org_id,
            m.TrainingSessionModel.owner_user_id == ctx.user_id,
        )
    )
    row = r.scalar_one_or_none()
    if not row:
        raise NotFoundError("Запись не найдена")
    return {"id": str(row.id), "title": row.title, "status": row.status, "payload": row.payload}


@router.post("/orgs/{org_id}/training", status_code=201)
async def create_training(
    org_id: UUID,
    body: ModuleItemBody,
    session: AsyncSession = Depends(get_session),
    ctx=Depends(require_org_access),
    __=Depends(require_module("M05")),
):
    row = m.TrainingSessionModel(
        organization_id=org_id,
        owner_user_id=ctx.user_id,
        title=body.title,
        status=body.status,
        payload=body.payload,
    )
    session.add(row)
    await session.commit()
    await session.refresh(row)
    return {"id": str(row.id), "title": row.title, "status": row.status, "payload": row.payload}


@router.get("/orgs/{org_id}/curricula")
async def list_curricula(
    org_id: UUID,
    session: AsyncSession = Depends(get_session),
    ctx=Depends(require_org_access),
    __=Depends(require_module("M06")),
):
    r = await session.execute(
        select(m.CurriculumProgramModel).where(
            m.CurriculumProgramModel.organization_id == org_id,
            m.CurriculumProgramModel.owner_user_id == ctx.user_id,
        )
    )
    return [_curriculum_json(x) for x in r.scalars()]


@router.get("/orgs/{org_id}/curricula/{item_id}")
async def get_curricula(
    org_id: UUID,
    item_id: UUID,
    session: AsyncSession = Depends(get_session),
    ctx=Depends(require_org_access),
    __=Depends(require_module("M06")),
):
    r = await session.execute(
        select(m.CurriculumProgramModel).where(
            m.CurriculumProgramModel.id == item_id,
            m.CurriculumProgramModel.organization_id == org_id,
            m.CurriculumProgramModel.owner_user_id == ctx.user_id,
        )
    )
    row = r.scalar_one_or_none()
    if not row:
        raise NotFoundError("Запись не найдена")
    return _curriculum_json(row)


@router.post("/orgs/{org_id}/curricula", status_code=201)
async def create_curricula(
    org_id: UUID,
    body: ModuleItemBody,
    session: AsyncSession = Depends(get_session),
    ctx=Depends(require_org_access),
    __=Depends(require_module("M06")),
):
    payload = dict(body.payload)
    row = m.CurriculumProgramModel(
        organization_id=org_id,
        owner_user_id=ctx.user_id,
        title=body.title,
        status=body.status,
        payload=payload,
        program_type=str(payload.get("program_type", "")),
        total_hours=int(payload.get("total_hours", 0) or 0),
        practice_percent=int(payload.get("practice_percent", 0) or 0),
    )
    session.add(row)
    await session.commit()
    await session.refresh(row)
    return _curriculum_json(row)


@router.get("/orgs/{org_id}/timesheet")
async def list_timesheet(
    org_id: UUID,
    session: AsyncSession = Depends(get_session),
    ctx=Depends(require_org_access),
    __=Depends(require_module("M07")),
):
    r = await session.execute(
        select(m.TimesheetMonthModel).where(
            m.TimesheetMonthModel.organization_id == org_id,
            m.TimesheetMonthModel.owner_user_id == ctx.user_id,
        )
    )
    return [_timesheet_month_json(x) for x in r.scalars()]


@router.get("/orgs/{org_id}/timesheet/{item_id}")
async def get_timesheet(
    org_id: UUID,
    item_id: UUID,
    session: AsyncSession = Depends(get_session),
    ctx=Depends(require_org_access),
    __=Depends(require_module("M07")),
):
    r = await session.execute(
        select(m.TimesheetMonthModel).where(
            m.TimesheetMonthModel.id == item_id,
            m.TimesheetMonthModel.organization_id == org_id,
            m.TimesheetMonthModel.owner_user_id == ctx.user_id,
        )
    )
    row = r.scalar_one_or_none()
    if not row:
        raise NotFoundError("Запись не найдена")
    return _timesheet_month_json(row)


@router.post("/orgs/{org_id}/timesheet", status_code=201)
async def create_timesheet(
    org_id: UUID,
    body: ModuleItemBody,
    session: AsyncSession = Depends(get_session),
    ctx=Depends(require_org_access),
    __=Depends(require_module("M07")),
):
    payload = dict(body.payload)
    row = m.TimesheetMonthModel(
        organization_id=org_id,
        owner_user_id=ctx.user_id,
        title=body.title,
        status=body.status,
        payload=payload,
        year=int(payload["year"]) if payload.get("year") is not None else None,
        month=int(payload["month"]) if payload.get("month") is not None else None,
    )
    session.add(row)
    await session.commit()
    await session.refresh(row)
    return _timesheet_month_json(row)


@router.get("/orgs/{org_id}/medical")
async def list_medical(
    org_id: UUID,
    session: AsyncSession = Depends(get_session),
    ctx=Depends(require_org_access),
    __=Depends(require_module("M08")),
):
    r = await session.execute(
        select(m.MedicalCampaignModel).where(
            m.MedicalCampaignModel.organization_id == org_id,
            m.MedicalCampaignModel.owner_user_id == ctx.user_id,
        )
    )
    return [_medical_campaign_json(x) for x in r.scalars()]


@router.get("/orgs/{org_id}/medical/{item_id}")
async def get_medical(
    org_id: UUID,
    item_id: UUID,
    session: AsyncSession = Depends(get_session),
    ctx=Depends(require_org_access),
    __=Depends(require_module("M08")),
):
    r = await session.execute(
        select(m.MedicalCampaignModel).where(
            m.MedicalCampaignModel.id == item_id,
            m.MedicalCampaignModel.organization_id == org_id,
            m.MedicalCampaignModel.owner_user_id == ctx.user_id,
        )
    )
    row = r.scalar_one_or_none()
    if not row:
        raise NotFoundError("Запись не найдена")
    return _medical_campaign_json(row)


@router.post("/orgs/{org_id}/medical", status_code=201)
async def create_medical(
    org_id: UUID,
    body: ModuleItemBody,
    session: AsyncSession = Depends(get_session),
    ctx=Depends(require_org_access),
    __=Depends(require_module("M08")),
):
    payload = dict(body.payload)
    row = m.MedicalCampaignModel(
        organization_id=org_id,
        owner_user_id=ctx.user_id,
        title=body.title,
        status=body.status,
        payload=payload,
        campaign_year=(
            int(payload["campaign_year"]) if payload.get("campaign_year") is not None else None
        ),
        campaign_kind=str(payload.get("campaign_kind", "periodic")),
    )
    session.add(row)
    await session.commit()
    await session.refresh(row)
    return _medical_campaign_json(row)


@router.get("/orgs/{org_id}/vaccination")
async def list_vaccination(
    org_id: UUID,
    session: AsyncSession = Depends(get_session),
    ctx=Depends(require_org_access),
    __=Depends(require_module("M09")),
):
    r = await session.execute(
        select(m.VaccinationEventModel).where(
            m.VaccinationEventModel.organization_id == org_id,
            m.VaccinationEventModel.owner_user_id == ctx.user_id,
        )
    )
    return [_vaccination_event_json(x) for x in r.scalars()]


@router.get("/orgs/{org_id}/vaccination/{item_id}")
async def get_vaccination(
    org_id: UUID,
    item_id: UUID,
    session: AsyncSession = Depends(get_session),
    ctx=Depends(require_org_access),
    __=Depends(require_module("M09")),
):
    r = await session.execute(
        select(m.VaccinationEventModel).where(
            m.VaccinationEventModel.id == item_id,
            m.VaccinationEventModel.organization_id == org_id,
            m.VaccinationEventModel.owner_user_id == ctx.user_id,
        )
    )
    row = r.scalar_one_or_none()
    if not row:
        raise NotFoundError("Запись не найдена")
    return _vaccination_event_json(row)


@router.post("/orgs/{org_id}/vaccination", status_code=201)
async def create_vaccination(
    org_id: UUID,
    body: ModuleItemBody,
    session: AsyncSession = Depends(get_session),
    ctx=Depends(require_org_access),
    __=Depends(require_module("M09")),
):
    payload = dict(body.payload)
    employee_id = payload.get("employee_id")
    row = m.VaccinationEventModel(
        organization_id=org_id,
        owner_user_id=ctx.user_id,
        title=body.title,
        status=body.status,
        payload=payload,
        employee_id=UUID(str(employee_id)) if employee_id else None,
        vaccine_code=str(payload.get("vaccine_code", "")),
        record_status=str(payload.get("record_status", "due")),
    )
    session.add(row)
    await session.commit()
    await session.refresh(row)
    return _vaccination_event_json(row)


@router.get("/orgs/{org_id}/risk_assessment")
async def list_risk_assessment(
    org_id: UUID,
    session: AsyncSession = Depends(get_session),
    ctx=Depends(require_org_access),
    __=Depends(require_module("M10")),
):
    r = await session.execute(
        select(m.RiskCardModel).where(
            m.RiskCardModel.organization_id == org_id, m.RiskCardModel.owner_user_id == ctx.user_id
        )
    )
    return [_risk_card_json(x) for x in r.scalars()]


@router.get("/orgs/{org_id}/risk_assessment/{item_id}")
async def get_risk_assessment(
    org_id: UUID,
    item_id: UUID,
    session: AsyncSession = Depends(get_session),
    ctx=Depends(require_org_access),
    __=Depends(require_module("M10")),
):
    r = await session.execute(
        select(m.RiskCardModel).where(
            m.RiskCardModel.id == item_id,
            m.RiskCardModel.organization_id == org_id,
            m.RiskCardModel.owner_user_id == ctx.user_id,
        )
    )
    row = r.scalar_one_or_none()
    if not row:
        raise NotFoundError("Запись не найдена")
    return _risk_card_json(row)


@router.post("/orgs/{org_id}/risk_assessment", status_code=201)
async def create_risk_assessment(
    org_id: UUID,
    body: ModuleItemBody,
    session: AsyncSession = Depends(get_session),
    ctx=Depends(require_org_access),
    __=Depends(require_module("M10")),
):
    payload = dict(body.payload)
    severity = int(payload.get("severity", 1))
    probability = int(payload.get("probability", 1))
    row = m.RiskCardModel(
        organization_id=org_id,
        owner_user_id=ctx.user_id,
        title=body.title,
        status=body.status,
        payload=payload,
        position_title=str(payload.get("position_title", "")),
        hazard_code=str(payload.get("hazard_code", "")),
        severity=severity,
        probability=probability,
        control_measures=payload.get("control_measures") or [],
    )
    session.add(row)
    await session.commit()
    await session.refresh(row)
    return _risk_card_json(row)


@router.get("/orgs/{org_id}/sout")
async def list_sout(
    org_id: UUID,
    session: AsyncSession = Depends(get_session),
    ctx=Depends(require_org_access),
    __=Depends(require_module("M11")),
):
    r = await session.execute(
        select(m.SoutWorkplaceModel).where(
            m.SoutWorkplaceModel.organization_id == org_id,
            m.SoutWorkplaceModel.owner_user_id == ctx.user_id,
        )
    )
    return [_sout_workplace_json(x) for x in r.scalars()]


@router.get("/orgs/{org_id}/sout/{item_id}")
async def get_sout(
    org_id: UUID,
    item_id: UUID,
    session: AsyncSession = Depends(get_session),
    ctx=Depends(require_org_access),
    __=Depends(require_module("M11")),
):
    r = await session.execute(
        select(m.SoutWorkplaceModel).where(
            m.SoutWorkplaceModel.id == item_id,
            m.SoutWorkplaceModel.organization_id == org_id,
            m.SoutWorkplaceModel.owner_user_id == ctx.user_id,
        )
    )
    row = r.scalar_one_or_none()
    if not row:
        raise NotFoundError("Запись не найдена")
    return _sout_workplace_json(row)


@router.post("/orgs/{org_id}/sout", status_code=201)
async def create_sout(
    org_id: UUID,
    body: ModuleItemBody,
    session: AsyncSession = Depends(get_session),
    ctx=Depends(require_org_access),
    __=Depends(require_module("M11")),
):
    payload = dict(body.payload)
    wp_number = str(payload.get("workplace_number") or f"wp-{uuid4().hex[:8]}")
    row = m.SoutWorkplaceModel(
        organization_id=org_id,
        owner_user_id=ctx.user_id,
        title=body.title,
        status=body.status,
        payload=payload,
        workplace_number=wp_number,
        factor_group=payload.get("factor_group"),
        assessment_class=payload.get("assessment_class"),
    )
    session.add(row)
    await session.commit()
    await session.refresh(row)
    return _sout_workplace_json(row)


@router.get("/orgs/{org_id}/ppe")
async def list_ppe(
    org_id: UUID,
    session: AsyncSession = Depends(get_session),
    ctx=Depends(require_org_access),
    __=Depends(require_module("M12")),
):
    r = await session.execute(
        select(m.PpeIssueModel).where(
            m.PpeIssueModel.organization_id == org_id, m.PpeIssueModel.owner_user_id == ctx.user_id
        )
    )
    return [_ppe_issue_json(x) for x in r.scalars()]


@router.get("/orgs/{org_id}/ppe/{item_id}")
async def get_ppe(
    org_id: UUID,
    item_id: UUID,
    session: AsyncSession = Depends(get_session),
    ctx=Depends(require_org_access),
    __=Depends(require_module("M12")),
):
    r = await session.execute(
        select(m.PpeIssueModel).where(
            m.PpeIssueModel.id == item_id,
            m.PpeIssueModel.organization_id == org_id,
            m.PpeIssueModel.owner_user_id == ctx.user_id,
        )
    )
    row = r.scalar_one_or_none()
    if not row:
        raise NotFoundError("Запись не найдена")
    return _ppe_issue_json(row)


@router.post("/orgs/{org_id}/ppe", status_code=201)
async def create_ppe(
    org_id: UUID,
    body: ModuleItemBody,
    session: AsyncSession = Depends(get_session),
    ctx=Depends(require_org_access),
    __=Depends(require_module("M12")),
):
    from domain.ppe.ppe_rules import replacement_due_date

    payload = dict(body.payload)
    issue_date_raw = payload.get("issue_date")
    issue_date_val = date.fromisoformat(issue_date_raw) if issue_date_raw else None
    wear_days = int(payload.get("wear_days", 0))
    row = m.PpeIssueModel(
        organization_id=org_id,
        owner_user_id=ctx.user_id,
        title=body.title,
        status=body.status,
        payload=payload,
        employee_id=UUID(str(payload["employee_id"])) if payload.get("employee_id") else None,
        etn_profession_code=str(payload.get("etn_profession_code", "")),
        ppe_norm_code=str(payload.get("ppe_norm_code", "")),
        issue_date=issue_date_val,
        wear_days=wear_days,
        replacement_due_date=(
            replacement_due_date(issue_date_val, wear_days)
            if issue_date_val and wear_days
            else None
        ),
    )
    session.add(row)
    await session.commit()
    await session.refresh(row)
    return _ppe_issue_json(row)


@router.get("/orgs/{org_id}/incidents")
async def list_incidents(
    org_id: UUID,
    session: AsyncSession = Depends(get_session),
    ctx=Depends(require_org_access),
    __=Depends(require_module("M13")),
):
    r = await session.execute(
        select(m.IncidentCaseModel).where(
            m.IncidentCaseModel.organization_id == org_id,
            m.IncidentCaseModel.owner_user_id == ctx.user_id,
        )
    )
    return [
        {"id": str(x.id), "title": x.title, "status": x.status, "payload": x.payload}
        for x in r.scalars()
    ]


@router.get("/orgs/{org_id}/incidents/{item_id}")
async def get_incidents(
    org_id: UUID,
    item_id: UUID,
    session: AsyncSession = Depends(get_session),
    ctx=Depends(require_org_access),
    __=Depends(require_module("M13")),
):
    r = await session.execute(
        select(m.IncidentCaseModel).where(
            m.IncidentCaseModel.id == item_id,
            m.IncidentCaseModel.organization_id == org_id,
            m.IncidentCaseModel.owner_user_id == ctx.user_id,
        )
    )
    row = r.scalar_one_or_none()
    if not row:
        raise NotFoundError("Запись не найдена")
    return {"id": str(row.id), "title": row.title, "status": row.status, "payload": row.payload}


@router.post("/orgs/{org_id}/incidents", status_code=201)
async def create_incidents(
    org_id: UUID,
    body: ModuleItemBody,
    session: AsyncSession = Depends(get_session),
    ctx=Depends(require_org_access),
    __=Depends(require_module("M13")),
):
    row = m.IncidentCaseModel(
        organization_id=org_id,
        owner_user_id=ctx.user_id,
        title=body.title,
        status=body.status,
        payload=body.payload,
    )
    session.add(row)
    await session.commit()
    await session.refresh(row)
    return {"id": str(row.id), "title": row.title, "status": row.status, "payload": row.payload}


@router.get("/orgs/{org_id}/work_permits")
async def list_work_permits(
    org_id: UUID,
    session: AsyncSession = Depends(get_session),
    ctx=Depends(require_org_access),
    __=Depends(require_module("M14")),
):
    r = await session.execute(
        select(m.WorkPermitModel).where(
            m.WorkPermitModel.organization_id == org_id,
            m.WorkPermitModel.owner_user_id == ctx.user_id,
        )
    )
    return [
        {"id": str(x.id), "title": x.title, "status": x.status, "payload": x.payload}
        for x in r.scalars()
    ]


@router.get("/orgs/{org_id}/work_permits/{item_id}")
async def get_work_permits(
    org_id: UUID,
    item_id: UUID,
    session: AsyncSession = Depends(get_session),
    ctx=Depends(require_org_access),
    __=Depends(require_module("M14")),
):
    r = await session.execute(
        select(m.WorkPermitModel).where(
            m.WorkPermitModel.id == item_id,
            m.WorkPermitModel.organization_id == org_id,
            m.WorkPermitModel.owner_user_id == ctx.user_id,
        )
    )
    row = r.scalar_one_or_none()
    if not row:
        raise NotFoundError("Запись не найдена")
    return {"id": str(row.id), "title": row.title, "status": row.status, "payload": row.payload}


@router.post("/orgs/{org_id}/work_permits", status_code=201)
async def create_work_permits(
    org_id: UUID,
    body: ModuleItemBody,
    session: AsyncSession = Depends(get_session),
    ctx=Depends(require_org_access),
    __=Depends(require_module("M14")),
):
    row = m.WorkPermitModel(
        organization_id=org_id,
        owner_user_id=ctx.user_id,
        title=body.title,
        status=body.status,
        payload=body.payload,
    )
    session.add(row)
    await session.commit()
    await session.refresh(row)
    return {"id": str(row.id), "title": row.title, "status": row.status, "payload": row.payload}


@router.get("/orgs/{org_id}/ot_plan")
async def list_ot_plan(
    org_id: UUID,
    session: AsyncSession = Depends(get_session),
    ctx=Depends(require_org_access),
    __=Depends(require_module("M16")),
):
    r = await session.execute(
        select(m.OtPlanItemModel).where(
            m.OtPlanItemModel.organization_id == org_id,
            m.OtPlanItemModel.owner_user_id == ctx.user_id,
        )
    )
    return [
        {"id": str(x.id), "title": x.title, "status": x.status, "payload": x.payload}
        for x in r.scalars()
    ]


@router.get("/orgs/{org_id}/ot_plan/{item_id}")
async def get_ot_plan(
    org_id: UUID,
    item_id: UUID,
    session: AsyncSession = Depends(get_session),
    ctx=Depends(require_org_access),
    __=Depends(require_module("M16")),
):
    r = await session.execute(
        select(m.OtPlanItemModel).where(
            m.OtPlanItemModel.id == item_id,
            m.OtPlanItemModel.organization_id == org_id,
            m.OtPlanItemModel.owner_user_id == ctx.user_id,
        )
    )
    row = r.scalar_one_or_none()
    if not row:
        raise NotFoundError("Запись не найдена")
    return {"id": str(row.id), "title": row.title, "status": row.status, "payload": row.payload}


@router.post("/orgs/{org_id}/ot_plan", status_code=201)
async def create_ot_plan(
    org_id: UUID,
    body: ModuleItemBody,
    session: AsyncSession = Depends(get_session),
    ctx=Depends(require_org_access),
    __=Depends(require_module("M16")),
):
    row = m.OtPlanItemModel(
        organization_id=org_id,
        owner_user_id=ctx.user_id,
        title=body.title,
        status=body.status,
        payload=body.payload,
    )
    session.add(row)
    await session.commit()
    await session.refresh(row)
    return {"id": str(row.id), "title": row.title, "status": row.status, "payload": row.payload}


@router.get("/orgs/{org_id}/sfr")
async def list_sfr(
    org_id: UUID,
    session: AsyncSession = Depends(get_session),
    ctx=Depends(require_org_access),
    __=Depends(require_module("M17")),
):
    r = await session.execute(
        select(m.SfrYearCaseModel).where(
            m.SfrYearCaseModel.organization_id == org_id,
            m.SfrYearCaseModel.owner_user_id == ctx.user_id,
        )
    )
    return [
        {"id": str(x.id), "title": x.title, "status": x.status, "payload": x.payload}
        for x in r.scalars()
    ]


@router.get("/orgs/{org_id}/sfr/{item_id}")
async def get_sfr(
    org_id: UUID,
    item_id: UUID,
    session: AsyncSession = Depends(get_session),
    ctx=Depends(require_org_access),
    __=Depends(require_module("M17")),
):
    r = await session.execute(
        select(m.SfrYearCaseModel).where(
            m.SfrYearCaseModel.id == item_id,
            m.SfrYearCaseModel.organization_id == org_id,
            m.SfrYearCaseModel.owner_user_id == ctx.user_id,
        )
    )
    row = r.scalar_one_or_none()
    if not row:
        raise NotFoundError("Запись не найдена")
    return {"id": str(row.id), "title": row.title, "status": row.status, "payload": row.payload}


@router.post("/orgs/{org_id}/sfr", status_code=201)
async def create_sfr(
    org_id: UUID,
    body: ModuleItemBody,
    session: AsyncSession = Depends(get_session),
    ctx=Depends(require_org_access),
    __=Depends(require_module("M17")),
):
    row = m.SfrYearCaseModel(
        organization_id=org_id,
        owner_user_id=ctx.user_id,
        title=body.title,
        status=body.status,
        payload=body.payload,
    )
    session.add(row)
    await session.commit()
    await session.refresh(row)
    return {"id": str(row.id), "title": row.title, "status": row.status, "payload": row.payload}


@router.get("/orgs/{org_id}/plant3d")
async def list_plant3d(
    org_id: UUID,
    session: AsyncSession = Depends(get_session),
    ctx=Depends(require_org_access),
    __=Depends(require_module("M18")),
):
    r = await session.execute(
        select(m.PlantSiteModel).where(
            m.PlantSiteModel.organization_id == org_id,
            m.PlantSiteModel.owner_user_id == ctx.user_id,
        )
    )
    return [
        {"id": str(x.id), "title": x.title, "status": x.status, "payload": x.payload}
        for x in r.scalars()
    ]


@router.get("/orgs/{org_id}/plant3d/{item_id}")
async def get_plant3d(
    org_id: UUID,
    item_id: UUID,
    session: AsyncSession = Depends(get_session),
    ctx=Depends(require_org_access),
    __=Depends(require_module("M18")),
):
    r = await session.execute(
        select(m.PlantSiteModel).where(
            m.PlantSiteModel.id == item_id,
            m.PlantSiteModel.organization_id == org_id,
            m.PlantSiteModel.owner_user_id == ctx.user_id,
        )
    )
    row = r.scalar_one_or_none()
    if not row:
        raise NotFoundError("Запись не найдена")
    return {"id": str(row.id), "title": row.title, "status": row.status, "payload": row.payload}


@router.post("/orgs/{org_id}/plant3d", status_code=201)
async def create_plant3d(
    org_id: UUID,
    body: ModuleItemBody,
    session: AsyncSession = Depends(get_session),
    ctx=Depends(require_org_access),
    __=Depends(require_module("M18")),
):
    row = m.PlantSiteModel(
        organization_id=org_id,
        owner_user_id=ctx.user_id,
        title=body.title,
        status=body.status,
        payload=body.payload,
    )
    session.add(row)
    await session.commit()
    await session.refresh(row)
    return {"id": str(row.id), "title": row.title, "status": row.status, "payload": row.payload}


@router.get("/orgs/{org_id}/exams")
async def list_exams(
    org_id: UUID,
    session: AsyncSession = Depends(get_session),
    ctx=Depends(require_org_access),
    __=Depends(require_module("M19")),
):
    r = await session.execute(
        select(m.ExamSessionModel).where(
            m.ExamSessionModel.organization_id == org_id,
            m.ExamSessionModel.owner_user_id == ctx.user_id,
        )
    )
    return [
        {"id": str(x.id), "title": x.title, "status": x.status, "payload": x.payload}
        for x in r.scalars()
    ]


@router.get("/orgs/{org_id}/exams/{item_id}")
async def get_exams(
    org_id: UUID,
    item_id: UUID,
    session: AsyncSession = Depends(get_session),
    ctx=Depends(require_org_access),
    __=Depends(require_module("M19")),
):
    r = await session.execute(
        select(m.ExamSessionModel).where(
            m.ExamSessionModel.id == item_id,
            m.ExamSessionModel.organization_id == org_id,
            m.ExamSessionModel.owner_user_id == ctx.user_id,
        )
    )
    row = r.scalar_one_or_none()
    if not row:
        raise NotFoundError("Запись не найдена")
    return {"id": str(row.id), "title": row.title, "status": row.status, "payload": row.payload}


@router.post("/orgs/{org_id}/exams", status_code=201)
async def create_exams(
    org_id: UUID,
    body: ModuleItemBody,
    session: AsyncSession = Depends(get_session),
    ctx=Depends(require_org_access),
    __=Depends(require_module("M19")),
):
    row = m.ExamSessionModel(
        organization_id=org_id,
        owner_user_id=ctx.user_id,
        title=body.title,
        status=body.status,
        payload=body.payload,
    )
    session.add(row)
    await session.commit()
    await session.refresh(row)
    return {"id": str(row.id), "title": row.title, "status": row.status, "payload": row.payload}


@router.get("/orgs/{org_id}/chatbot_courses")
async def list_chatbot_courses(
    org_id: UUID,
    session: AsyncSession = Depends(get_session),
    ctx=Depends(require_org_access),
    __=Depends(require_module("M20")),
):
    r = await session.execute(
        select(m.ChatbotCourseModel).where(
            m.ChatbotCourseModel.organization_id == org_id,
            m.ChatbotCourseModel.owner_user_id == ctx.user_id,
        )
    )
    return [
        {"id": str(x.id), "title": x.title, "status": x.status, "payload": x.payload}
        for x in r.scalars()
    ]


@router.get("/orgs/{org_id}/chatbot_courses/{item_id}")
async def get_chatbot_courses(
    org_id: UUID,
    item_id: UUID,
    session: AsyncSession = Depends(get_session),
    ctx=Depends(require_org_access),
    __=Depends(require_module("M20")),
):
    r = await session.execute(
        select(m.ChatbotCourseModel).where(
            m.ChatbotCourseModel.id == item_id,
            m.ChatbotCourseModel.organization_id == org_id,
            m.ChatbotCourseModel.owner_user_id == ctx.user_id,
        )
    )
    row = r.scalar_one_or_none()
    if not row:
        raise NotFoundError("Запись не найдена")
    return {"id": str(row.id), "title": row.title, "status": row.status, "payload": row.payload}


@router.post("/orgs/{org_id}/chatbot_courses", status_code=201)
async def create_chatbot_courses(
    org_id: UUID,
    body: ModuleItemBody,
    session: AsyncSession = Depends(get_session),
    ctx=Depends(require_org_access),
    __=Depends(require_module("M20")),
):
    row = m.ChatbotCourseModel(
        organization_id=org_id,
        owner_user_id=ctx.user_id,
        title=body.title,
        status=body.status,
        payload=body.payload,
    )
    session.add(row)
    await session.commit()
    await session.refresh(row)
    return {"id": str(row.id), "title": row.title, "status": row.status, "payload": row.payload}


@router.get("/orgs/{org_id}/equipment")
async def list_equipment(
    org_id: UUID,
    session: AsyncSession = Depends(get_session),
    ctx=Depends(require_org_access),
    __=Depends(require_module("M21")),
):
    r = await session.execute(
        select(m.EquipmentUnitModel).where(
            m.EquipmentUnitModel.organization_id == org_id,
            m.EquipmentUnitModel.owner_user_id == ctx.user_id,
        )
    )
    return [
        {"id": str(x.id), "title": x.title, "status": x.status, "payload": x.payload}
        for x in r.scalars()
    ]


@router.get("/orgs/{org_id}/equipment/{item_id}")
async def get_equipment(
    org_id: UUID,
    item_id: UUID,
    session: AsyncSession = Depends(get_session),
    ctx=Depends(require_org_access),
    __=Depends(require_module("M21")),
):
    r = await session.execute(
        select(m.EquipmentUnitModel).where(
            m.EquipmentUnitModel.id == item_id,
            m.EquipmentUnitModel.organization_id == org_id,
            m.EquipmentUnitModel.owner_user_id == ctx.user_id,
        )
    )
    row = r.scalar_one_or_none()
    if not row:
        raise NotFoundError("Запись не найдена")
    return {"id": str(row.id), "title": row.title, "status": row.status, "payload": row.payload}


@router.post("/orgs/{org_id}/equipment", status_code=201)
async def create_equipment(
    org_id: UUID,
    body: ModuleItemBody,
    session: AsyncSession = Depends(get_session),
    ctx=Depends(require_org_access),
    __=Depends(require_module("M21")),
):
    row = m.EquipmentUnitModel(
        organization_id=org_id,
        owner_user_id=ctx.user_id,
        title=body.title,
        status=body.status,
        payload=body.payload,
    )
    session.add(row)
    await session.commit()
    await session.refresh(row)
    return {"id": str(row.id), "title": row.title, "status": row.status, "payload": row.payload}
