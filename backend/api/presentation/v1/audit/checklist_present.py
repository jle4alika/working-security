"""Сериализация пункта чек-листа с привязкой к reference_editions."""

from __future__ import annotations

from typing import Any
from uuid import UUID

from domains.ot.infrastructure.models import AuditChecklistItemModel, ReferenceEditionModel


def edition_snapshot(edition: ReferenceEditionModel | None) -> dict[str, Any] | None:
    if edition is None:
        return None
    return {
        "id": str(edition.id),
        "code": edition.code,
        "version": edition.version,
        "published_at": edition.published_at.isoformat() if edition.published_at else None,
        "source_uri": edition.source_uri,
    }


def checklist_item_json(
    row: AuditChecklistItemModel,
    *,
    edition: ReferenceEditionModel | None = None,
) -> dict[str, Any]:
    return {
        "id": str(row.id),
        "text": row.text,
        "edition_id": str(row.edition_id) if row.edition_id else None,
        "edition": edition_snapshot(edition),
        "industry_block": row.industry_block,
        "penalties": row.penalties,
    }


def edition_lookup(editions: list[ReferenceEditionModel]) -> dict[UUID, ReferenceEditionModel]:
    return {e.id: e for e in editions}
