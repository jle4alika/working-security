"""М04 — анкета, состав пакета и сборка ZIP через documents.render."""

from __future__ import annotations

from uuid import UUID

from fastapi import APIRouter, Depends
from pydantic import BaseModel, Field
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from common.exceptions.errors import NotFoundError
from domains.ot.infrastructure import models as m
from infrastructure.document_generation.document_pack import (
    build_document_pack_render_context,
    compute_questionnaire_gaps,
)
from infrastructure.document_generation.task_enqueue import enqueue_render_document
from infrastructure.postgres.session import get_session
from presentation.v1.dependencies.module_access import require_module
from presentation.v1.dependencies.org_access import require_org_access

router = APIRouter(tags=["document_pack"])


async def _m04_deliverables_for_pack(session: AsyncSession) -> list[dict[str, str]]:
    """Строки module_deliverables M04 + метаданные document_templates (storage_key / edition)."""
    r = await session.execute(
        select(m.ModuleDeliverableModel).where(m.ModuleDeliverableModel.module_code == "M04")
    )
    deliverable_rows = list(r.scalars())
    template_codes = {
        str(row.template_code).strip()
        for row in deliverable_rows
        if (row.template_code or "").strip()
    }
    templates_by_code: dict[str, m.DocumentTemplateModel] = {}
    if template_codes:
        t = await session.execute(
            select(m.DocumentTemplateModel).where(
                m.DocumentTemplateModel.module_code == "M04",
                m.DocumentTemplateModel.template_code.in_(template_codes),
            )
        )
        for tpl in t.scalars():
            templates_by_code[tpl.template_code] = tpl

    items: list[dict[str, str]] = []
    for row in deliverable_rows:
        template_code = row.template_code or ""
        tpl = templates_by_code.get(template_code)
        edition_id = ""
        storage_key = ""
        if tpl is not None:
            storage_key = (tpl.storage_key or "").strip()
            if tpl.edition_id is not None:
                edition_id = str(tpl.edition_id)
        items.append(
            {
                "code": row.code,
                "title": row.title,
                "template_code": template_code,
                "storage_key": storage_key,
                "edition_id": edition_id,
            }
        )
    return items


class QuestionnaireBody(BaseModel):
    sheets: dict[str, dict] = Field(default_factory=dict)


class GeneratePackBody(BaseModel):
    run_id: UUID | None = None
    questionnaire: dict[str, dict] | None = None
    include_readme_docx: bool = True


@router.get("/orgs/{org_id}/document_pack/deliverables")
async def list_document_pack_deliverables(
    _org_id: UUID,
    session: AsyncSession = Depends(get_session),
    _ctx=Depends(require_org_access),
    __=Depends(require_module("M04")),
):
    r = await session.execute(
        select(m.ModuleDeliverableModel)
        .where(m.ModuleDeliverableModel.module_code == "M04")
        .order_by(m.ModuleDeliverableModel.code)
    )
    return [
        {
            "code": row.code,
            "title": row.title,
            "template_code": row.template_code,
        }
        for row in r.scalars()
    ]


@router.post("/orgs/{org_id}/document_pack/questionnaire", status_code=201)
async def upload_document_pack_questionnaire(
    org_id: UUID,
    body: QuestionnaireBody,
    session: AsyncSession = Depends(get_session),
    ctx=Depends(require_org_access),
    __=Depends(require_module("M04")),
):
    gaps = compute_questionnaire_gaps(body.sheets)
    row = m.DocumentPackRunModel(
        organization_id=org_id,
        owner_user_id=ctx.user_id,
        title="Анкета пакета документов",
        status="questionnaire",
        payload={"questionnaire": body.sheets, "gaps": gaps},
    )
    session.add(row)
    await session.commit()
    await session.refresh(row)
    return {
        "run_id": str(row.id),
        "gaps": gaps,
        "questionnaire_complete": len(gaps) == 0,
    }


@router.post("/orgs/{org_id}/document_pack/generate")
async def generate_document_pack(
    org_id: UUID,
    body: GeneratePackBody,
    session: AsyncSession = Depends(get_session),
    ctx=Depends(require_org_access),
    __=Depends(require_module("M04")),
):
    run: m.DocumentPackRunModel | None = None
    if body.run_id:
        r = await session.execute(
            select(m.DocumentPackRunModel).where(
                m.DocumentPackRunModel.id == body.run_id,
                m.DocumentPackRunModel.organization_id == org_id,
                m.DocumentPackRunModel.owner_user_id == ctx.user_id,
            )
        )
        run = r.scalar_one_or_none()
        if not run:
            raise NotFoundError("Запуск пакета не найден")

    if body.questionnaire is not None:
        questionnaire = body.questionnaire
    elif run is not None:
        questionnaire = (run.payload or {}).get("questionnaire", {})
    else:
        questionnaire = {}
    gaps = compute_questionnaire_gaps(questionnaire)

    deliverables = await _m04_deliverables_for_pack(session)

    org_row = await session.get(m.OrganizationModel, org_id)
    org_name = org_row.name if org_row else ""
    org_details = dict(org_row.details or {}) if org_row else {}

    if run is None:
        run = m.DocumentPackRunModel(
            organization_id=org_id,
            owner_user_id=ctx.user_id,
            title="Сборка пакета документов",
            status="building",
            payload={"questionnaire": questionnaire, "gaps": gaps},
        )
        session.add(run)
    else:
        run.status = "building"
        payload = dict(run.payload or {})
        payload["questionnaire"] = questionnaire
        payload["gaps"] = gaps
        run.payload = payload

    await session.flush()

    context = build_document_pack_render_context(
        deliverables=deliverables,
        questionnaire=questionnaire,
        gaps=gaps,
        organization_id=org_id,
        include_readme_docx=body.include_readme_docx,
        organization_name=org_name,
        organization_details=org_details,
    )
    template_code = "document_pack.archive_zip"
    task = enqueue_render_document(
        template_code=template_code,
        organization_id=str(org_id),
        context=context,
        owner_user_id=str(ctx.user_id),
        document_pack_run_id=str(run.id),
    )
    payload = dict(run.payload or {})
    payload["task_id"] = task.id
    run.payload = payload
    await session.commit()

    return {
        "async": True,
        "task_id": task.id,
        "run_id": str(run.id),
        "template_code": template_code,
        "gaps": gaps,
        "job_path": f"/api/v1/orgs/{org_id}/jobs/{task.id}",
    }
