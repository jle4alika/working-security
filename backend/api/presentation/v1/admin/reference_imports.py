"""Admin-пайплайн импорта справочников приложений Б/Г."""

from __future__ import annotations

from uuid import UUID

from fastapi import APIRouter, Depends, File, Form, UploadFile
from sqlalchemy.ext.asyncio import AsyncSession

from application.imports.reference_import import (
    apply_parsed_payload,
    get_job_or_404,
    resolve_edition_id,
    validate_parsed_payload,
)
from domain.imports.reference_kinds import resolve_reference_import_kind
from domains.ot.infrastructure.persistence.reference_import_jobs import (
    SqlAlchemyEditionLookup,
    SqlAlchemyReferenceImportJobs,
)
from domains.users.infrastructure.models import UserModel
from infrastructure.importers.reference_import import parse_reference_import_file
from infrastructure.postgres.session import get_session
from presentation.v1.admin.deps import require_admin, require_admin_read

router = APIRouter(prefix="/admin", tags=["admin"])


async def _read_payload(kind: str, file: UploadFile) -> tuple[str, object]:
    resolved = resolve_reference_import_kind(kind)
    content = await file.read()
    payload = parse_reference_import_file(
        kind=resolved,
        filename=file.filename or "",
        content=content,
    )
    return resolved, payload


@router.post("/reference-imports/{kind}/validate")
async def validate_reference_import(
    kind: str,
    file: UploadFile = File(...),
    edition_code: str | None = Form(default=None),
    edition_version: str | None = Form(default=None),
    _: UserModel = Depends(require_admin),
    session: AsyncSession = Depends(get_session),
):
    resolved, payload = await _read_payload(kind, file)
    await resolve_edition_id(
        SqlAlchemyEditionLookup(session),
        edition_code=edition_code,
        edition_version=edition_version,
        required=False,
    )
    return validate_parsed_payload(resolved, payload)


@router.post("/reference-imports/{kind}/apply")
async def apply_reference_import(
    kind: str,
    file: UploadFile = File(...),
    edition_code: str | None = Form(default=None),
    edition_version: str | None = Form(default=None),
    dry_run: bool = Form(default=False),
    admin: UserModel = Depends(require_admin),
    session: AsyncSession = Depends(get_session),
):
    resolved, payload = await _read_payload(kind, file)
    edition_id = await resolve_edition_id(
        SqlAlchemyEditionLookup(session),
        edition_code=edition_code,
        edition_version=edition_version,
        required=not dry_run,
    )
    report = validate_parsed_payload(resolved, payload)
    if dry_run:
        return report
    job = await apply_parsed_payload(
        kind=resolved,
        payload=payload,
        actor_user_id=admin.id,
        edition_id=edition_id,
        jobs=SqlAlchemyReferenceImportJobs(session),
    )
    return {
        "job_id": str(job.id),
        "status": job.status,
        "kind": job.kind,
        "edition_id": str(job.edition_id) if job.edition_id else None,
        "valid": report["valid"],
        "errors": report["errors"],
        "summary": report["summary"],
    }


@router.get("/reference-imports/jobs/{job_id}")
async def get_reference_import_job(
    job_id: UUID,
    _: UserModel = Depends(require_admin_read),
    session: AsyncSession = Depends(get_session),
):
    return await get_job_or_404(SqlAlchemyReferenceImportJobs(session), job_id)
