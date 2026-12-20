"""Массовый импорт справочника пунктов чек-листа (приложение А)."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from common.exceptions.errors import AppError
from domains.ot.infrastructure.models import AuditChecklistItemModel, ReferenceEditionModel
from infrastructure.importers.audit_checklist import ChecklistImportError, ParsedChecklistRow


@dataclass(frozen=True)
class ResolvedChecklistRow:
    text: str
    industry_block: str
    edition_id: UUID | None
    penalties: dict[str, Any]


async def _edition_maps(
    session: AsyncSession,
) -> tuple[dict[UUID, ReferenceEditionModel], dict[tuple[str, str], UUID]]:
    result = await session.execute(select(ReferenceEditionModel))
    by_id: dict[UUID, ReferenceEditionModel] = {}
    by_code_version: dict[tuple[str, str], UUID] = {}
    for edition in result.scalars().all():
        by_id[edition.id] = edition
        by_code_version[(edition.code, edition.version)] = edition.id
    return by_id, by_code_version


async def resolve_checklist_rows(
    session: AsyncSession,
    parsed: list[ParsedChecklistRow],
) -> list[ResolvedChecklistRow]:
    by_id, by_code_version = await _edition_maps(session)
    resolved: list[ResolvedChecklistRow] = []
    errors: list[dict[str, Any]] = []

    for row in parsed:
        edition_id = row.edition_id
        if edition_id is None and row.edition_code and row.edition_version:
            key = (row.edition_code, row.edition_version)
            edition_id = by_code_version.get(key)
            if edition_id is None:
                errors.append(
                    {
                        "line": row.line,
                        "field": "edition_code",
                        "message": f"Редакция {row.edition_code}/{row.edition_version} не найдена",
                    }
                )
                continue
        if edition_id is not None and edition_id not in by_id:
            errors.append(
                {
                    "line": row.line,
                    "field": "edition_id",
                    "message": "Редакция не найдена в reference_editions",
                }
            )
            continue
        if not row.text.strip():
            errors.append(
                {"line": row.line, "field": "text", "message": "Текст пункта обязателен"},
            )
            continue
        resolved.append(
            ResolvedChecklistRow(
                text=row.text.strip(),
                industry_block=row.industry_block or "",
                edition_id=edition_id,
                penalties=row.penalties,
            )
        )

    if errors:
        raise ChecklistImportError("Ошибки импорта чек-листа", errors=errors)
    if not resolved:
        raise ChecklistImportError("Нет валидных строк для импорта")
    return resolved


async def ensure_edition_exists(session: AsyncSession, edition_id: UUID | None) -> None:
    if edition_id is None:
        return
    r = await session.execute(
        select(ReferenceEditionModel.id).where(ReferenceEditionModel.id == edition_id)
    )
    if r.scalar_one_or_none() is None:
        raise AppError("Редакция не найдена в reference_editions")


async def persist_checklist_rows(
    session: AsyncSession,
    rows: list[ResolvedChecklistRow],
) -> list[AuditChecklistItemModel]:
    created: list[AuditChecklistItemModel] = []
    for row in rows:
        model = AuditChecklistItemModel(
            text=row.text,
            edition_id=row.edition_id,
            industry_block=row.industry_block,
            penalties=row.penalties,
        )
        session.add(model)
        created.append(model)
    await session.flush()
    return created
