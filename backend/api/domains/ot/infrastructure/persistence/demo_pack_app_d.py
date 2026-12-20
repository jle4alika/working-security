"""Идемпотентный демо-пакет приложения Д (макеты кабинета, не норматив)."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from domains.ot.infrastructure.models import (
    AuditChecklistItemModel,
    DocumentTemplateModel,
    LegalDocumentVersionModel,
    ReferenceEditionModel,
)

_DEMO_PACK_PATH = Path(__file__).resolve().parents[4] / "data" / "demo_packs" / "app_d_demo.json"


def _load_pack() -> dict[str, Any]:
    with _DEMO_PACK_PATH.open(encoding="utf-8") as fh:
        return json.load(fh)


async def import_appendix_d_demo_pack(session: AsyncSession) -> dict[str, int]:
    pack = _load_pack()
    edition_cfg = pack["edition"]
    r = await session.execute(
        select(ReferenceEditionModel).where(
            ReferenceEditionModel.code == edition_cfg["code"],
            ReferenceEditionModel.version == edition_cfg["version"],
        )
    )
    edition = r.scalar_one_or_none()
    if edition is None:
        edition = ReferenceEditionModel(
            code=edition_cfg["code"],
            version=edition_cfg["version"],
            source_uri=edition_cfg.get("source_uri"),
        )
        session.add(edition)
        await session.flush()
    edition_id = edition.id

    legal_count = 0
    for row in pack.get("legal_documents", []):
        ex = await session.execute(
            select(LegalDocumentVersionModel).where(
                LegalDocumentVersionModel.slug == row["slug"],
                LegalDocumentVersionModel.version == row["version"],
            )
        )
        if ex.scalar_one_or_none() is None:
            session.add(
                LegalDocumentVersionModel(
                    slug=row["slug"],
                    version=row["version"],
                    url=row.get("url", ""),
                )
            )
            legal_count += 1

    template_count = 0
    for row in pack.get("document_templates", []):
        ex = await session.execute(
            select(DocumentTemplateModel).where(
                DocumentTemplateModel.module_code == row["module_code"],
                DocumentTemplateModel.template_code == row["template_code"],
                DocumentTemplateModel.edition_id == edition_id,
            )
        )
        existing = ex.scalar_one_or_none()
        if existing is None:
            session.add(
                DocumentTemplateModel(
                    module_code=row["module_code"],
                    template_code=row["template_code"],
                    edition_id=edition_id,
                    storage_key=row.get("storage_key", ""),
                    title=row.get("title", ""),
                )
            )
            template_count += 1
        elif not (existing.storage_key or "").strip() and row.get("storage_key"):
            existing.storage_key = row["storage_key"]
            existing.title = row.get("title", existing.title)

    checklist_count = 0
    for row in pack.get("audit_checklist", []):
        text = row["text"]
        ex = await session.execute(
            select(AuditChecklistItemModel).where(
                AuditChecklistItemModel.text == text,
                AuditChecklistItemModel.edition_id == edition_id,
            )
        )
        if ex.scalar_one_or_none() is None:
            session.add(
                AuditChecklistItemModel(
                    text=text,
                    edition_id=edition_id,
                    industry_block=row.get("industry_block", ""),
                    penalties=row.get("penalties", {}),
                )
            )
            checklist_count += 1

    await session.flush()
    return {
        "reference_editions": 1,
        "legal_documents": legal_count,
        "document_templates": template_count,
        "audit_checklist_items": checklist_count,
    }
