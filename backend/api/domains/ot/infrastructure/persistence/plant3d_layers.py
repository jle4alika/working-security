"""Агрегация слоёв 3D-карты (М18): read-model из payload модулей org."""

from __future__ import annotations

from typing import Any
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from domains.ot.infrastructure import models as m

LAYER_DEFINITIONS: dict[str, dict[str, str]] = {
    "sout": {"title": "Классы СОУТ", "source_module": "M11"},
    "risks": {"title": "Проф. риски", "source_module": "M10"},
    "incidents": {"title": "Происшествия", "source_module": "M13"},
    "headcount": {"title": "Численность", "source_module": "M05"},
    "equipment": {"title": "Оборудование", "source_module": "M21"},
}

LAYER_FETCHERS: dict[str, type] = {
    "sout": m.SoutWorkplaceModel,
    "risks": m.RiskCardModel,
    "incidents": m.IncidentCaseModel,
    "headcount": m.TrainingSessionModel,
    "equipment": m.EquipmentUnitModel,
}


def list_layer_catalog() -> list[dict[str, str]]:
    return [
        {"code": code, "title": meta["title"], "source_module": meta["source_module"]}
        for code, meta in LAYER_DEFINITIONS.items()
    ]


async def fetch_layer_points(
    session: AsyncSession,
    *,
    organization_id: UUID,
    owner_user_id: UUID,
    layer_code: str,
) -> list[dict[str, Any]]:
    meta = LAYER_DEFINITIONS.get(layer_code)
    model = LAYER_FETCHERS.get(layer_code)
    if not meta or not model:
        return []
    r = await session.execute(
        select(model).where(
            model.organization_id == organization_id,
            model.owner_user_id == owner_user_id,
        )
    )
    points: list[dict[str, Any]] = []
    for row in r.scalars():
        geom = (row.payload or {}).get("map_geometry") or {}
        points.append(
            {
                "source_id": str(row.id),
                "title": row.title,
                "status": row.status,
                "geometry": geom,
                "layer_value": (row.payload or {}).get("layer_value"),
            }
        )
    return points
