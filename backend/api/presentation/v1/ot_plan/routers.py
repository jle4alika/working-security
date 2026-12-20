from __future__ import annotations

from datetime import date
from uuid import UUID

from fastapi import APIRouter, Depends
from pydantic import BaseModel, Field
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from common.exceptions.errors import AppError, NotFoundError
from domains.ot.infrastructure.models import (
    IncidentCaseModel,
    OtAnnualPlanModel,
    OtBudgetLineModel,
    OtPlanItemModel,
    PrescriptionRoundModel,
    PrescriptionViolationModel,
    RiskCardModel,
)
from domain.ot_plan.item_status import ITEM_STATUSES, SOURCE_TYPES, can_transition_item
from domain.ot_plan.plan_collector import (
    budget_vs_payroll_fraction,
    collect_from_sources,
)
from domains.ot.infrastructure.persistence.file_access import FileAccessService
from infrastructure.postgres.session import get_session
from presentation.v1.dependencies.module_access import require_module
from presentation.v1.dependencies.org_access import OrgAccessContext, require_org_access

router = APIRouter(tags=["ot_plan"])


class AnnualPlanBody(BaseModel):
    title: str = Field(min_length=1, max_length=512)
    plan_year: int = Field(ge=2000, le=2100)


class PlanItemBody(BaseModel):
    title: str = Field(min_length=1, max_length=512)
    source_type: str = Field(default="manual", max_length=32)
    due_date: date | None = None
    responsible_employee_id: UUID | None = None
    payload: dict = Field(default_factory=dict)


class PlanItemPatchBody(BaseModel):
    title: str | None = Field(default=None, max_length=512)
    item_status: str | None = Field(default=None, max_length=32)
    due_date: date | None = None
    responsible_employee_id: UUID | None = None
    confirmation_file_id: UUID | None = None
    payload: dict | None = None


class BudgetLineBody(BaseModel):
    category: str = Field(min_length=1, max_length=128)
    planned_amount_kopecks: int = Field(ge=0)
    actual_amount_kopecks: int = Field(default=0, ge=0)


class BudgetCompareBody(BaseModel):
    payroll_kopecks: int = Field(ge=0)


async def _require_annual_plan(
    session: AsyncSession,
    *,
    org_id: UUID,
    owner_user_id: UUID,
    plan_year: int,
) -> OtAnnualPlanModel:
    r = await session.execute(
        select(OtAnnualPlanModel).where(
            OtAnnualPlanModel.organization_id == org_id,
            OtAnnualPlanModel.owner_user_id == owner_user_id,
            OtAnnualPlanModel.plan_year == plan_year,
        )
    )
    row = r.scalar_one_or_none()
    if not row:
        raise NotFoundError("Годовой план не найден")
    return row


@router.post("/orgs/{org_id}/ot_plan/annual", status_code=201)
async def create_annual_plan(
    org_id: UUID,
    body: AnnualPlanBody,
    session: AsyncSession = Depends(get_session),
    ctx: OrgAccessContext = Depends(require_org_access),
    _=Depends(require_module("M16")),
):
    existing = (
        await session.execute(
            select(OtAnnualPlanModel).where(
                OtAnnualPlanModel.organization_id == org_id,
                OtAnnualPlanModel.owner_user_id == ctx.user_id,
                OtAnnualPlanModel.plan_year == body.plan_year,
            )
        )
    ).scalar_one_or_none()
    if existing:
        raise AppError("План на этот год уже существует")
    row = OtAnnualPlanModel(
        organization_id=org_id,
        owner_user_id=ctx.user_id,
        title=body.title,
        plan_year=body.plan_year,
        status="active",
        payload={},
    )
    session.add(row)
    await session.commit()
    await session.refresh(row)
    return {
        "id": str(row.id),
        "title": row.title,
        "plan_year": row.plan_year,
        "status": row.status,
    }


@router.get("/orgs/{org_id}/ot_plan/annual/{plan_year}")
async def get_annual_plan(
    org_id: UUID,
    plan_year: int,
    session: AsyncSession = Depends(get_session),
    ctx: OrgAccessContext = Depends(require_org_access),
    _=Depends(require_module("M16")),
):
    plan = await _require_annual_plan(
        session, org_id=org_id, owner_user_id=ctx.user_id, plan_year=plan_year
    )
    items_r = await session.execute(
        select(OtPlanItemModel).where(OtPlanItemModel.annual_plan_id == plan.id)
    )
    items = [
        {
            "id": str(i.id),
            "title": i.title,
            "source_type": i.source_type,
            "source_id": str(i.source_id) if i.source_id else None,
            "item_status": i.item_status,
            "due_date": i.due_date.isoformat() if i.due_date else None,
            "responsible_employee_id": (
                str(i.responsible_employee_id) if i.responsible_employee_id else None
            ),
            "payload": i.payload,
        }
        for i in items_r.scalars()
    ]
    return {"id": str(plan.id), "plan_year": plan.plan_year, "title": plan.title, "items": items}


@router.post("/orgs/{org_id}/ot_plan/annual/{plan_year}/collect")
async def collect_plan_items(
    org_id: UUID,
    plan_year: int,
    session: AsyncSession = Depends(get_session),
    ctx: OrgAccessContext = Depends(require_org_access),
    _=Depends(require_module("M16")),
):
    plan = await _require_annual_plan(
        session, org_id=org_id, owner_user_id=ctx.user_id, plan_year=plan_year
    )
    existing_r = await session.execute(
        select(OtPlanItemModel.source_type, OtPlanItemModel.source_id).where(
            OtPlanItemModel.annual_plan_id == plan.id,
            OtPlanItemModel.source_id.isnot(None),
        )
    )
    existing_keys = {(st, sid) for st, sid in existing_r.all() if sid is not None}

    viol_r = await session.execute(
        select(
            PrescriptionViolationModel.id,
            PrescriptionViolationModel.measure,
            PrescriptionViolationModel.due_date,
            PrescriptionViolationModel.responsible_employee_id,
            PrescriptionRoundModel.organization_id,
            PrescriptionRoundModel.owner_user_id,
        )
        .join(
            PrescriptionRoundModel, PrescriptionViolationModel.round_id == PrescriptionRoundModel.id
        )
        .where(
            PrescriptionRoundModel.organization_id == org_id,
            PrescriptionRoundModel.owner_user_id == ctx.user_id,
            PrescriptionViolationModel.remediated_at.is_(None),
        )
    )
    violations = [
        (vid, measure, due, emp)
        for vid, measure, due, emp, oid, ouid in viol_r.all()
        if oid == org_id and ouid == ctx.user_id
    ]

    inc_r = await session.execute(
        select(
            IncidentCaseModel.id, IncidentCaseModel.title, IncidentCaseModel.investigation_due_at
        ).where(
            IncidentCaseModel.organization_id == org_id,
            IncidentCaseModel.owner_user_id == ctx.user_id,
            IncidentCaseModel.workflow_status != "closed",
        )
    )
    open_incidents = [(iid, title, due.date() if due else None) for iid, title, due in inc_r.all()]

    risk_r = await session.execute(
        select(RiskCardModel.id, RiskCardModel.title).where(
            RiskCardModel.organization_id == org_id,
            RiskCardModel.owner_user_id == ctx.user_id,
        )
    )
    risks = list(risk_r.all())

    collected = collect_from_sources(
        violations=violations,
        open_incidents=open_incidents,
        risk_cards=risks,
        existing_keys=existing_keys,
    )
    created = 0
    for item in collected:
        session.add(
            OtPlanItemModel(
                organization_id=org_id,
                owner_user_id=ctx.user_id,
                annual_plan_id=plan.id,
                title=item.title,
                status="active",
                source_type=item.source_type,
                source_id=item.source_id,
                item_status="planned",
                due_date=item.due_date,
                responsible_employee_id=item.responsible_employee_id,
                payload={},
            )
        )
        created += 1
    await session.commit()
    return {"collected": created}


@router.post("/orgs/{org_id}/ot_plan/annual/{plan_year}/items", status_code=201)
async def add_plan_item(
    org_id: UUID,
    plan_year: int,
    body: PlanItemBody,
    session: AsyncSession = Depends(get_session),
    ctx: OrgAccessContext = Depends(require_org_access),
    _=Depends(require_module("M16")),
):
    if body.source_type not in SOURCE_TYPES:
        raise AppError(f"Недопустимый source_type: {body.source_type}")
    plan = await _require_annual_plan(
        session, org_id=org_id, owner_user_id=ctx.user_id, plan_year=plan_year
    )
    row = OtPlanItemModel(
        organization_id=org_id,
        owner_user_id=ctx.user_id,
        annual_plan_id=plan.id,
        title=body.title,
        status="active",
        source_type=body.source_type,
        item_status="planned",
        due_date=body.due_date,
        responsible_employee_id=body.responsible_employee_id,
        payload=body.payload,
    )
    session.add(row)
    await session.commit()
    await session.refresh(row)
    return {"id": str(row.id), "title": row.title, "item_status": row.item_status}


@router.patch("/orgs/{org_id}/ot_plan/items/{item_id}")
async def patch_plan_item(
    org_id: UUID,
    item_id: UUID,
    body: PlanItemPatchBody,
    session: AsyncSession = Depends(get_session),
    ctx: OrgAccessContext = Depends(require_org_access),
    _=Depends(require_module("M16")),
):
    r = await session.execute(
        select(OtPlanItemModel).where(
            OtPlanItemModel.id == item_id,
            OtPlanItemModel.organization_id == org_id,
            OtPlanItemModel.owner_user_id == ctx.user_id,
        )
    )
    row = r.scalar_one_or_none()
    if not row:
        raise NotFoundError("Пункт плана не найден")
    if body.item_status is not None:
        if body.item_status not in ITEM_STATUSES:
            raise AppError(f"Недопустимый item_status: {body.item_status}")
        if body.item_status != row.item_status and not can_transition_item(
            row.item_status, body.item_status
        ):
            raise AppError(f"Переход {row.item_status} → {body.item_status} недопустим")
    if body.title is not None:
        row.title = body.title
    if body.item_status is not None:
        row.item_status = body.item_status
    if body.due_date is not None:
        row.due_date = body.due_date
    if body.responsible_employee_id is not None:
        row.responsible_employee_id = body.responsible_employee_id
    if body.confirmation_file_id is not None:
        row.confirmation_file_id = body.confirmation_file_id
    if body.payload is not None:
        row.payload = body.payload
    await session.commit()
    await session.refresh(row)
    return {
        "id": str(row.id),
        "title": row.title,
        "item_status": row.item_status,
        "due_date": row.due_date.isoformat() if row.due_date else None,
    }


@router.get("/orgs/{org_id}/ot_plan/annual/{plan_year}/budget")
async def list_budget_lines(
    org_id: UUID,
    plan_year: int,
    session: AsyncSession = Depends(get_session),
    ctx: OrgAccessContext = Depends(require_org_access),
    _=Depends(require_module("M16")),
):
    plan = await _require_annual_plan(
        session, org_id=org_id, owner_user_id=ctx.user_id, plan_year=plan_year
    )
    r = await session.execute(
        select(OtBudgetLineModel).where(OtBudgetLineModel.annual_plan_id == plan.id)
    )
    return [
        {
            "id": str(b.id),
            "category": b.category,
            "planned_amount_kopecks": b.planned_amount_kopecks,
            "actual_amount_kopecks": b.actual_amount_kopecks,
        }
        for b in r.scalars()
    ]


@router.post("/orgs/{org_id}/ot_plan/annual/{plan_year}/budget", status_code=201)
async def upsert_budget_line(
    org_id: UUID,
    plan_year: int,
    body: BudgetLineBody,
    session: AsyncSession = Depends(get_session),
    ctx: OrgAccessContext = Depends(require_org_access),
    _=Depends(require_module("M16")),
):
    plan = await _require_annual_plan(
        session, org_id=org_id, owner_user_id=ctx.user_id, plan_year=plan_year
    )
    r = await session.execute(
        select(OtBudgetLineModel).where(
            OtBudgetLineModel.annual_plan_id == plan.id,
            OtBudgetLineModel.category == body.category,
        )
    )
    line = r.scalar_one_or_none()
    if line:
        line.planned_amount_kopecks = body.planned_amount_kopecks
        line.actual_amount_kopecks = body.actual_amount_kopecks
    else:
        line = OtBudgetLineModel(
            annual_plan_id=plan.id,
            category=body.category,
            planned_amount_kopecks=body.planned_amount_kopecks,
            actual_amount_kopecks=body.actual_amount_kopecks,
        )
        session.add(line)
    await session.commit()
    await session.refresh(line)
    return {
        "id": str(line.id),
        "category": line.category,
        "planned_amount_kopecks": line.planned_amount_kopecks,
        "actual_amount_kopecks": line.actual_amount_kopecks,
    }


@router.post("/orgs/{org_id}/ot_plan/annual/{plan_year}/budget/compare-tk225")
async def compare_budget_tk225(
    org_id: UUID,
    plan_year: int,
    body: BudgetCompareBody,
    session: AsyncSession = Depends(get_session),
    ctx: OrgAccessContext = Depends(require_org_access),
    _=Depends(require_module("M16")),
):
    plan = await _require_annual_plan(
        session, org_id=org_id, owner_user_id=ctx.user_id, plan_year=plan_year
    )
    r = await session.execute(
        select(OtBudgetLineModel).where(OtBudgetLineModel.annual_plan_id == plan.id)
    )
    planned = sum(b.planned_amount_kopecks for b in r.scalars())
    return budget_vs_payroll_fraction(
        planned_kopecks=planned,
        payroll_kopecks=body.payroll_kopecks,
    )


async def _annual_plan_items(session: AsyncSession, annual_plan_id: UUID) -> list[dict]:
    items_r = await session.execute(
        select(OtPlanItemModel).where(OtPlanItemModel.annual_plan_id == annual_plan_id)
    )
    return [
        {
            "title": i.title,
            "source_type": i.source_type,
            "item_status": i.item_status,
            "due_date": i.due_date.isoformat() if i.due_date else None,
        }
        for i in items_r.scalars()
    ]


@router.post("/orgs/{org_id}/ot_plan/annual/{plan_year}/documents/word")
async def ot_plan_annual_word(
    org_id: UUID,
    plan_year: int,
    session: AsyncSession = Depends(get_session),
    ctx: OrgAccessContext = Depends(require_org_access),
    _=Depends(require_module("M16")),
):
    plan = await _require_annual_plan(
        session, org_id=org_id, owner_user_id=ctx.user_id, plan_year=plan_year
    )
    items = await _annual_plan_items(session, plan.id)
    template_code = "ot_plan.annual_word"
    context = {
        "title": plan.title,
        "organization_id": str(org_id),
        "plan_year": plan.plan_year,
        "items": items,
    }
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


@router.post("/orgs/{org_id}/ot_plan/annual/{plan_year}/documents/excel")
async def ot_plan_annual_excel(
    org_id: UUID,
    plan_year: int,
    session: AsyncSession = Depends(get_session),
    ctx: OrgAccessContext = Depends(require_org_access),
    _=Depends(require_module("M16")),
):
    plan = await _require_annual_plan(
        session, org_id=org_id, owner_user_id=ctx.user_id, plan_year=plan_year
    )
    items = await _annual_plan_items(session, plan.id)
    template_code = "ot_plan.annual_xlsx"
    context = {
        "title": plan.title,
        "organization_id": str(org_id),
        "plan_year": plan.plan_year,
        "items": items,
    }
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
