from __future__ import annotations

from uuid import UUID

from fastapi import APIRouter, Depends
from fastapi.responses import Response
from sqlalchemy.ext.asyncio import AsyncSession

from domains.ot.infrastructure.persistence.file_access import FileAccessService
from infrastructure.postgres.session import get_session
from presentation.v1.dependencies.org_access import OrgAccessContext, require_org_access

router = APIRouter(tags=["files"])


@router.get("/orgs/{org_id}/files/{file_id}")
async def download_org_file(
    org_id: UUID,
    file_id: UUID,
    session: AsyncSession = Depends(get_session),
    ctx: OrgAccessContext = Depends(require_org_access),
):
    file_access = FileAccessService()
    downloaded = await file_access.get_for_download(
        session,
        file_id=file_id,
        organization_id=org_id,
        owner_user_id=ctx.user_id,
    )
    return Response(
        content=downloaded.data,
        media_type=downloaded.reference.mime_type,
        headers={"Content-Disposition": f'attachment; filename="{file_id}{_suffix(downloaded)}"'},
    )


def _suffix(downloaded) -> str:
    mime = downloaded.reference.mime_type
    if "wordprocessingml" in mime:
        return ".docx"
    if "spreadsheetml" in mime:
        return ".xlsx"
    if mime == "application/zip":
        return ".zip"
    return ".bin"
