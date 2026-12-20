from __future__ import annotations

from uuid import UUID

from fastapi import APIRouter, Depends, Query
from fastapi.responses import Response
from sqlalchemy.ext.asyncio import AsyncSession

from application.cockpit.share import CockpitShareService
from application.cockpit.summary_word import build_cockpit_summary_word_context
from core.config import settings
from domains.ot.infrastructure.persistence.cockpit_read_model import (
    materialize_feed,
    materialize_org_radar,
    materialize_stub_summary,
    materialize_stub_tasks,
    require_owned_organization,
)
from domains.ot.infrastructure.persistence.file_access import FileAccessService
from domains.users.infrastructure.models import UserModel
from domains.users.infrastructure.auth import current_active_user
from infrastructure.postgres.session import get_session
from presentation.v1.cockpit.dependencies import get_cockpit_share_service
from presentation.v1.dependencies.module_access import require_module
from presentation.v1.dependencies.org_access import OrgAccessContext, require_org_access

router = APIRouter(prefix="/cockpit", tags=["cockpit"])
public_router = APIRouter(tags=["cockpit"])


@router.get("/summary")
async def cockpit_summary(
    user: UserModel = Depends(current_active_user),
    session: AsyncSession = Depends(get_session),
    _=Depends(require_module("M15")),
):
    return await materialize_stub_summary(session, user.id)


@router.get("/tasks")
async def cockpit_tasks(
    user: UserModel = Depends(current_active_user),
    session: AsyncSession = Depends(get_session),
    _=Depends(require_module("M15")),
):
    return await materialize_stub_tasks(session, user.id)


@router.get("/orgs/{org_id}/radar")
async def cockpit_org_radar(
    org_id: UUID,
    ctx: OrgAccessContext = Depends(require_org_access),
    session: AsyncSession = Depends(get_session),
    _=Depends(require_module("M15")),
):
    return await materialize_org_radar(session, ctx.user_id, org_id)


@router.get("/feed")
async def cockpit_feed(
    user: UserModel = Depends(current_active_user),
    session: AsyncSession = Depends(get_session),
    organization_id: UUID | None = Query(default=None),
    _=Depends(require_module("M15")),
):
    if organization_id is not None:
        await require_owned_organization(session, user_id=user.id, organization_id=organization_id)
    return await materialize_feed(session, user.id, org_id=organization_id)


@router.get("/orgs/{org_id}/feed")
async def cockpit_org_feed(
    org_id: UUID,
    ctx: OrgAccessContext = Depends(require_org_access),
    session: AsyncSession = Depends(get_session),
    _=Depends(require_module("M15")),
):
    return await materialize_feed(session, ctx.user_id, org_id=org_id)


@router.post("/reports/summary-word")
async def cockpit_summary_word(
    user: UserModel = Depends(current_active_user),
    session: AsyncSession = Depends(get_session),
    _=Depends(require_module("M15")),
):
    summary = await materialize_stub_summary(session, user.id)
    template_code = "cockpit.summary_word"
    context = build_cockpit_summary_word_context(summary)
    file_ref = await FileAccessService().save_rendered_document(
        session,
        template_code=template_code,
        owner_user_id=user.id,
        organization_id=None,
        context=context,
    )
    await session.commit()
    return {
        "async": False,
        "template_code": template_code,
        "file_id": str(file_ref.id),
        "size_bytes": file_ref.size_bytes,
        "mime_type": file_ref.mime_type,
        "download_path": f"/api/v1/cockpit/files/{file_ref.id}",
    }


@router.post("/orgs/{org_id}/share")
async def cockpit_share(
    org_id: UUID,
    _ctx: OrgAccessContext = Depends(require_org_access),
    service: CockpitShareService = Depends(get_cockpit_share_service),
    _=Depends(require_module("M15")),
):
    created = await service.create_share(
        organization_id=org_id,
        ttl_days=settings.PUBLIC_COCKPIT_SHARE_TTL_DAYS,
    )
    return {"public_url": created.public_url, "expires_at": created.expires_at}


@public_router.get("/public/cockpit-reports/{token}")
async def public_cockpit_report(
    token: str,
    service: CockpitShareService = Depends(get_cockpit_share_service),
):
    return await service.load_public_snapshot(token)


@router.get("/files/{file_id}")
async def download_cockpit_file(
    file_id: UUID,
    user: UserModel = Depends(current_active_user),
    session: AsyncSession = Depends(get_session),
    _=Depends(require_module("M15")),
):
    downloaded = await FileAccessService().get_owned_cockpit_file(
        session,
        file_id=file_id,
        owner_user_id=user.id,
    )
    suffix = ".docx" if "wordprocessingml" in downloaded.reference.mime_type else ".bin"
    return Response(
        content=downloaded.data,
        media_type=downloaded.reference.mime_type,
        headers={"Content-Disposition": f'attachment; filename="{file_id}{suffix}"'},
    )
