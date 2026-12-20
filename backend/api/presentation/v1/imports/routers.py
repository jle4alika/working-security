"""Единый фасад импортов org: POST …/imports/{type}, GET …/imports/jobs/{id}."""

from __future__ import annotations

from uuid import UUID

from fastapi import APIRouter, Depends
from pydantic import BaseModel, Field
from sqlalchemy.ext.asyncio import AsyncSession

from domains.ot.infrastructure.persistence.employee_import_jobs import (
    create_employee_import_job,
    import_job_json,
    require_employee_import_job,
)
from domain.imports.registry import resolve_import_type
from infrastructure.postgres.session import get_session
from presentation.v1.dependencies.module_access import require_module
from presentation.v1.dependencies.org_access import OrgAccessContext, require_org_access

router = APIRouter(tags=["imports"])


class OrgImportCreateBody(BaseModel):
    title: str = Field(min_length=1, max_length=512)
    file_b64: str | None = Field(
        default=None,
        description="Содержимое файла (base64) для парсера импорта",
    )


@router.post("/orgs/{org_id}/imports/{import_type}", status_code=202)
async def create_org_import(
    org_id: UUID,
    import_type: str,
    body: OrgImportCreateBody,
    session: AsyncSession = Depends(get_session),
    ctx: OrgAccessContext = Depends(require_org_access),
    _=Depends(require_module("M05")),
):
    resolved = resolve_import_type(import_type)
    row = await create_employee_import_job(
        session,
        org_id=org_id,
        owner_user_id=ctx.user_id,
        import_type=resolved,
        title=body.title,
        file_b64=body.file_b64,
        allow_empty_file=False,
    )
    return import_job_json(row, import_type=resolved)


@router.get("/orgs/{org_id}/imports/jobs/{job_id}")
async def get_org_import_job(
    org_id: UUID,
    job_id: UUID,
    session: AsyncSession = Depends(get_session),
    ctx: OrgAccessContext = Depends(require_org_access),
    _=Depends(require_module("M05")),
):
    row = await require_employee_import_job(
        session, org_id=org_id, job_id=job_id, owner_user_id=ctx.user_id
    )
    return import_job_json(row)
