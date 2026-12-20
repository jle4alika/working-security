"""М18 — слои 3D-карты (read-model)."""

from __future__ import annotations

from uuid import UUID

from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from common.exceptions.errors import NotFoundError
from domains.ot.infrastructure import models as m
from domains.ot.infrastructure.persistence.file_access import FileAccessService
from domains.ot.infrastructure.persistence.plant3d_layers import (
    fetch_layer_points,
    list_layer_catalog,
)
from presentation.v1.dependencies.module_access import require_module
from presentation.v1.dependencies.org_access import OrgAccessContext, require_org_access
from infrastructure.postgres.session import get_session

router = APIRouter(tags=["plant3d"])


@router.get("/orgs/{org_id}/plant3d/layers/catalog")
async def plant3d_layer_catalog(
    org_id: UUID,
    ctx: OrgAccessContext = Depends(require_org_access),
    __=Depends(require_module("M18")),
):
    _ = org_id, ctx
    return {"layers": list_layer_catalog()}


@router.get("/orgs/{org_id}/plant3d/{site_id}/layers")
async def plant3d_site_layers(
    org_id: UUID,
    site_id: UUID,
    session: AsyncSession = Depends(get_session),
    ctx: OrgAccessContext = Depends(require_org_access),
    __=Depends(require_module("M18")),
):
    r = await session.execute(
        select(m.PlantSiteModel).where(
            m.PlantSiteModel.id == site_id,
            m.PlantSiteModel.organization_id == org_id,
            m.PlantSiteModel.owner_user_id == ctx.user_id,
        )
    )
    site = r.scalar_one_or_none()
    if not site:
        raise NotFoundError("Площадка не найдена")
    layout = (site.payload or {}).get("layout") or {}
    enabled = (site.payload or {}).get("enabled_layers") or list_layer_catalog()
    enabled_codes = (
        [x["code"] if isinstance(x, dict) else x for x in enabled]
        if isinstance(enabled, list)
        else []
    )
    layer_data = {}
    for code in enabled_codes:
        layer_data[code] = await fetch_layer_points(
            session,
            organization_id=org_id,
            owner_user_id=ctx.user_id,
            layer_code=code,
        )
    return {
        "site_id": str(site.id),
        "title": site.title,
        "layout": layout,
        "layers": layer_data,
    }


@router.get("/orgs/{org_id}/plant3d/layers/{layer_code}/data")
async def plant3d_layer_data(
    org_id: UUID,
    layer_code: str,
    session: AsyncSession = Depends(get_session),
    ctx: OrgAccessContext = Depends(require_org_access),
    __=Depends(require_module("M18")),
):
    points = await fetch_layer_points(
        session,
        organization_id=org_id,
        owner_user_id=ctx.user_id,
        layer_code=layer_code,
    )
    return {"layer_code": layer_code, "points": points}


async def _require_site(
    session: AsyncSession,
    *,
    org_id: UUID,
    site_id: UUID,
    owner_user_id,
) -> m.PlantSiteModel:
    r = await session.execute(
        select(m.PlantSiteModel).where(
            m.PlantSiteModel.id == site_id,
            m.PlantSiteModel.organization_id == org_id,
            m.PlantSiteModel.owner_user_id == owner_user_id,
        )
    )
    site = r.scalar_one_or_none()
    if not site:
        raise NotFoundError("Площадка не найдена")
    return site


def _export_payload(org_id: UUID, template_code: str, file_ref) -> dict:
    return {
        "template_code": template_code,
        "file_id": str(file_ref.id),
        "size_bytes": file_ref.size_bytes,
        "mime_type": file_ref.mime_type,
        "download_path": f"/api/v1/orgs/{org_id}/files/{file_ref.id}",
    }


@router.post("/orgs/{org_id}/plant3d/{site_id}/documents/word")
async def plant3d_site_word(
    org_id: UUID,
    site_id: UUID,
    session: AsyncSession = Depends(get_session),
    ctx: OrgAccessContext = Depends(require_org_access),
    __=Depends(require_module("M18")),
):
    site = await _require_site(session, org_id=org_id, site_id=site_id, owner_user_id=ctx.user_id)
    template_code = "plant3d.site_word"
    enabled = (site.payload or {}).get("enabled_layers") or []
    context = {
        "title": f"3D-карта: {site.title}",
        "organization_id": str(org_id),
        "resource_id": str(site.id),
        "resource_title": site.title,
        "status": site.status,
        "detail": f"Активных слоёв: {len(enabled) if isinstance(enabled, list) else 0}",
    }
    file_ref = await FileAccessService().save_rendered_document(
        session,
        template_code=template_code,
        owner_user_id=ctx.user_id,
        organization_id=org_id,
        context=context,
    )
    await session.commit()
    return _export_payload(org_id, template_code, file_ref)


@router.post("/orgs/{org_id}/plant3d/{site_id}/documents/excel")
async def plant3d_site_excel(
    org_id: UUID,
    site_id: UUID,
    session: AsyncSession = Depends(get_session),
    ctx: OrgAccessContext = Depends(require_org_access),
    __=Depends(require_module("M18")),
):
    site = await _require_site(session, org_id=org_id, site_id=site_id, owner_user_id=ctx.user_id)
    template_code = "plant3d.site_xlsx"
    context = {
        "title": f"3D-карта: {site.title}",
        "organization_id": str(org_id),
        "resource_id": str(site.id),
        "resource_title": site.title,
        "status": site.status,
        "detail": "Краткая выгрузка слоёв — не печать A4",
    }
    file_ref = await FileAccessService().save_rendered_document(
        session,
        template_code=template_code,
        owner_user_id=ctx.user_id,
        organization_id=org_id,
        context=context,
    )
    await session.commit()
    return _export_payload(org_id, template_code, file_ref)
