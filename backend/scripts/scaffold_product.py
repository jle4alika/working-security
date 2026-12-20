#!/usr/bin/env python3
"""Генерация каркаса моделей и CRUD-роутеров модулей М01–М21."""

from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MODULES = [
    ("M01", "audit", "audit_inspections", "AuditInspection"),
    ("M02", "prescriptions", "prescription_rounds", "PrescriptionRound"),
    ("M03", "instructions", "instruction_projects", "InstructionProject"),
    ("M04", "document_pack", "document_pack_runs", "DocumentPackRun"),
    ("M05", "training", "training_sessions", "TrainingSession"),
    ("M06", "curricula", "curriculum_programs", "CurriculumProgram"),
    ("M07", "timesheet", "timesheet_months", "TimesheetMonth"),
    ("M08", "medical", "medical_campaigns", "MedicalCampaign"),
    ("M09", "vaccination", "vaccination_events", "VaccinationEvent"),
    ("M10", "risk_assessment", "risk_cards", "RiskCard"),
    ("M11", "sout", "sout_workplaces", "SoutWorkplace"),
    ("M12", "ppe", "ppe_issues", "PpeIssue"),
    ("M13", "incidents", "incident_cases", "IncidentCase"),
    ("M14", "work_permits", "work_permits", "WorkPermit"),
    ("M16", "ot_plan", "ot_plan_items", "OtPlanItem"),
    ("M17", "sfr", "sfr_year_cases", "SfrYearCase"),
    ("M18", "plant3d", "plant_sites", "PlantSite"),
    ("M19", "exams", "exam_sessions", "ExamSession"),
    ("M20", "chatbot_courses", "chatbot_courses", "ChatbotCourse"),
    ("M21", "equipment", "equipment_units", "EquipmentUnit"),
]

ROUTER = ROOT / "api" / "presentation" / "v1" / "modules" / "generated_routers.py"
ROUTER.parent.mkdir(parents=True, exist_ok=True)

lines = [
    '"""Автогенерируемые CRUD-роутеры модулей (scripts/scaffold_product.py)."""',
    "from __future__ import annotations",
    "from uuid import UUID",
    "from fastapi import APIRouter, Depends",
    "from sqlalchemy import select",
    "from sqlalchemy.ext.asyncio import AsyncSession",
    "from pydantic import BaseModel, Field",
    "from common.exceptions.errors import NotFoundError",
    "from infrastructure.postgres.session import get_session",
    "from domains.ot.infrastructure import models as m",
    "from presentation.v1.dependencies.org_access import require_org_access",
    "from presentation.v1.dependencies.module_access import require_module",
    "",
    'router = APIRouter(tags=["modules"])',
    "",
    "class ModuleItemBody(BaseModel):",
    "    title: str = Field(min_length=1, max_length=512)",
    '    status: str = Field(default="active", max_length=64)',
    "    payload: dict = Field(default_factory=dict)",
    "",
]

for code, slug, table, cls_name in MODULES:
    model = f"m.{cls_name}Model"
    path = f"/orgs/{{org_id}}/{slug}"
    lines += [
        f'@router.get("{path}")',
        f'async def list_{slug}(org_id: UUID, session: AsyncSession = Depends(get_session), ctx=Depends(require_org_access), __=Depends(require_module("{code}"))):',
        f"    r = await session.execute(select({model}).where({model}.organization_id == org_id, {model}.owner_user_id == ctx.user_id))",
        f'    return [{{"id": str(x.id), "title": x.title, "status": x.status, "payload": x.payload}} for x in r.scalars()]',
        "",
        f'@router.get("{path}/{{item_id}}")',
        f'async def get_{slug}(org_id: UUID, item_id: UUID, session: AsyncSession = Depends(get_session), ctx=Depends(require_org_access), __=Depends(require_module("{code}"))):',
        f"    r = await session.execute(select({model}).where({model}.id == item_id, {model}.organization_id == org_id, {model}.owner_user_id == ctx.user_id))",
        f"    row = r.scalar_one_or_none()",
        f"    if not row:",
        f'        raise NotFoundError("Запись не найдена")',
        f'    return {{"id": str(row.id), "title": row.title, "status": row.status, "payload": row.payload}}',
        "",
        f'@router.post("{path}", status_code=201)',
        f'async def create_{slug}(org_id: UUID, body: ModuleItemBody, session: AsyncSession = Depends(get_session), ctx=Depends(require_org_access), __=Depends(require_module("{code}"))):',
        f"    row = {model}(organization_id=org_id, owner_user_id=ctx.user_id, title=body.title, status=body.status, payload=body.payload)",
        f"    session.add(row)",
        f"    await session.commit()",
        f"    await session.refresh(row)",
        f'    return {{"id": str(row.id), "title": row.title, "status": row.status, "payload": row.payload}}',
        "",
    ]

ROUTER.write_text("\n".join(lines), encoding="utf-8")
print("Wrote", ROUTER)
