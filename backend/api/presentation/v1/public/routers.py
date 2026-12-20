from __future__ import annotations

from fastapi import APIRouter, Depends, Query

from common.exceptions.errors import NotFoundError
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from domains.ot.infrastructure.models import (
    DocumentTemplateModel,
    FaqEntryModel,
    LegalDocumentVersionModel,
    ModuleDefinitionModel,
    ReferenceEditionModel,
    TariffModuleAccessModel,
    TariffPlanModel,
)
from infrastructure.postgres.session import get_session

router = APIRouter(prefix="/public", tags=["public"])


@router.get("/billing")
async def get_billing(
    period: str = Query("month", pattern="^(month|year)$"),
    session: AsyncSession = Depends(get_session),
):
    plans = (
        (await session.execute(select(TariffPlanModel).order_by(TariffPlanModel.sort_order)))
        .scalars()
        .all()
    )
    modules = (await session.execute(select(ModuleDefinitionModel))).scalars().all()
    faq = (
        (await session.execute(select(FaqEntryModel).order_by(FaqEntryModel.sort_order)))
        .scalars()
        .all()
    )
    return {
        "period": period,
        "trial_days": 14,
        "tariffs": [
            {
                "code": p.code,
                "name": p.name,
                "org_limit": p.org_limit,
                "price": p.yearly_price if period == "year" else p.monthly_price,
                "monthly_equivalent": p.yearly_price // 12 if period == "year" else p.monthly_price,
                "includes_extended": p.includes_extended_modules,
                "recommended": p.is_recommended,
            }
            for p in plans
        ],
        "modules": [
            {"code": m.code, "group": m.group_key, "title": m.title, "extended": m.is_extended}
            for m in modules
        ],
        "faq": [{"question": f.question, "answer_html": f.answer_html} for f in faq],
    }


@router.get("/modules")
async def list_public_modules(session: AsyncSession = Depends(get_session)):
    modules = (await session.execute(select(ModuleDefinitionModel))).scalars().all()
    return [{"code": m.code, "slug": m.slug, "title": m.title} for m in modules]


@router.get("/modules/{code}")
async def get_public_module(code: str, session: AsyncSession = Depends(get_session)):
    r = await session.execute(
        select(ModuleDefinitionModel).where(ModuleDefinitionModel.code == code.upper())
    )
    m = r.scalar_one_or_none()
    if not m:
        raise NotFoundError("Модуль не найден")
    return {"code": m.code, "title": m.title, "description": m.public_description}


@router.get("/faq")
async def public_faq(session: AsyncSession = Depends(get_session)):
    faq = (
        (await session.execute(select(FaqEntryModel).order_by(FaqEntryModel.sort_order)))
        .scalars()
        .all()
    )
    return [{"question": f.question, "answer_html": f.answer_html} for f in faq]


@router.get("/legal-documents")
async def list_legal_document_versions(session: AsyncSession = Depends(get_session)):
    rows = (
        (
            await session.execute(
                select(LegalDocumentVersionModel).order_by(
                    LegalDocumentVersionModel.slug, LegalDocumentVersionModel.version
                )
            )
        )
        .scalars()
        .all()
    )
    return [
        {
            "id": str(row.id),
            "slug": row.slug,
            "version": row.version,
            "url": row.url,
        }
        for row in rows
    ]


@router.get("/document-forms")
async def list_document_forms_catalog(
    module_code: str | None = None,
    session: AsyncSession = Depends(get_session),
):
    """Каталог форм приложения Б (`document_templates` + редакция)."""
    stmt = select(DocumentTemplateModel, ReferenceEditionModel).outerjoin(
        ReferenceEditionModel, DocumentTemplateModel.edition_id == ReferenceEditionModel.id
    )
    if module_code:
        stmt = stmt.where(DocumentTemplateModel.module_code == module_code.upper())
    stmt = stmt.order_by(
        DocumentTemplateModel.module_code,
        DocumentTemplateModel.template_code,
    )
    rows = (await session.execute(stmt)).all()
    return [
        {
            "id": str(tpl.id),
            "module_code": tpl.module_code,
            "template_code": tpl.template_code,
            "title": tpl.title,
            "storage_key": tpl.storage_key,
            "edition": (
                {
                    "id": str(ed.id),
                    "code": ed.code,
                    "version": ed.version,
                }
                if ed is not None
                else None
            ),
        }
        for tpl, ed in rows
    ]
