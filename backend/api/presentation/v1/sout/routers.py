from __future__ import annotations

import base64
from uuid import UUID, uuid4

from fastapi import APIRouter, Depends
from fastapi.responses import Response
from pydantic import BaseModel, Field
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from common.exceptions.errors import AppError, NotFoundError
from domains.ot.infrastructure.models import (
    OrganizationModel,
    SoutImportJobModel,
    SoutWorkplaceModel,
)
from application.sout.fgis_export import build_fgis_xml
from domains.ot.infrastructure.persistence.file_access import FileAccessService
from infrastructure.importers.sout_csv import (
    coerce_sout_int,
    load_sout_import_stub_file,
    map_sout_row,
    parse_sout_simple_csv,
)
from infrastructure.postgres.session import get_session
from presentation.v1.dependencies.module_access import require_module
from presentation.v1.dependencies.org_access import OrgAccessContext, require_org_access

router = APIRouter(tags=["sout"])


class SoutPatchBody(BaseModel):
    title: str | None = Field(default=None, max_length=512)
    status: str | None = Field(default=None, max_length=64)
    workplace_number: str | None = Field(default=None, max_length=64)
    factor_group: int | None = Field(default=None, ge=1, le=14)
    assessment_class: int | None = Field(default=None, ge=1, le=4)
    employee_id: UUID | None = None
    payload: dict | None = None


class SoutImportCreateBody(BaseModel):
    title: str = Field(min_length=1, max_length=512)
    source_type: str = Field(default="excel", max_length=32)
    file_b64: str | None = None
    use_stub_file: bool = False


class SoutImportMappingBody(BaseModel):
    column_mapping: dict = Field(default_factory=dict)


def _workplace_json(row: SoutWorkplaceModel) -> dict:
    return {
        "id": str(row.id),
        "title": row.title,
        "status": row.status,
        "workplace_number": row.workplace_number,
        "factor_group": row.factor_group,
        "assessment_class": row.assessment_class,
        "employee_id": str(row.employee_id) if row.employee_id else None,
        "payload": row.payload,
    }


def _import_job_json(row: SoutImportJobModel) -> dict:
    return {
        "id": str(row.id),
        "title": row.title,
        "status": row.status,
        "source_type": row.source_type,
        "column_mapping": row.column_mapping,
        "payload": row.payload,
    }


async def _require_workplace(
    session: AsyncSession,
    *,
    org_id: UUID,
    workplace_id: UUID,
    owner_user_id: UUID,
) -> SoutWorkplaceModel:
    r = await session.execute(
        select(SoutWorkplaceModel).where(
            SoutWorkplaceModel.id == workplace_id,
            SoutWorkplaceModel.organization_id == org_id,
            SoutWorkplaceModel.owner_user_id == owner_user_id,
        )
    )
    row = r.scalar_one_or_none()
    if not row:
        raise NotFoundError("Рабочее место не найдено")
    return row


async def _require_import_job(
    session: AsyncSession,
    *,
    org_id: UUID,
    job_id: UUID,
    owner_user_id: UUID,
) -> SoutImportJobModel:
    r = await session.execute(
        select(SoutImportJobModel).where(
            SoutImportJobModel.id == job_id,
            SoutImportJobModel.organization_id == org_id,
            SoutImportJobModel.owner_user_id == owner_user_id,
        )
    )
    row = r.scalar_one_or_none()
    if not row:
        raise NotFoundError("Импорт СОУТ не найден")
    return row


@router.patch("/orgs/{org_id}/sout/{workplace_id}")
async def patch_workplace(
    org_id: UUID,
    workplace_id: UUID,
    body: SoutPatchBody,
    session: AsyncSession = Depends(get_session),
    ctx: OrgAccessContext = Depends(require_org_access),
    _=Depends(require_module("M11")),
):
    row = await _require_workplace(
        session, org_id=org_id, workplace_id=workplace_id, owner_user_id=ctx.user_id
    )
    if body.workplace_number is not None and body.workplace_number != row.workplace_number:
        exists = await session.execute(
            select(SoutWorkplaceModel.id).where(
                SoutWorkplaceModel.organization_id == org_id,
                SoutWorkplaceModel.workplace_number == body.workplace_number,
                SoutWorkplaceModel.id != workplace_id,
            )
        )
        if exists.scalar_one_or_none():
            raise AppError("Номер рабочего места уже занят в организации")
        row.workplace_number = body.workplace_number
    if body.title is not None:
        row.title = body.title
    if body.status is not None:
        row.status = body.status
    if body.factor_group is not None:
        row.factor_group = body.factor_group
    if body.assessment_class is not None:
        row.assessment_class = body.assessment_class
    if body.employee_id is not None:
        row.employee_id = body.employee_id
    if body.payload is not None:
        row.payload = body.payload
    await session.commit()
    await session.refresh(row)
    return _workplace_json(row)


@router.post("/orgs/{org_id}/sout/imports", status_code=201)
async def create_sout_import(
    org_id: UUID,
    body: SoutImportCreateBody,
    session: AsyncSession = Depends(get_session),
    ctx: OrgAccessContext = Depends(require_org_access),
    _=Depends(require_module("M11")),
):
    if body.source_type == "xls":
        raise AppError("Формат .xls: сохраните как .xlsx перед импортом")
    parsed_rows: list[dict] = []
    parse_meta: dict = {}
    if body.file_b64:
        try:
            raw = base64.b64decode(body.file_b64, validate=True)
        except Exception as exc:
            raise AppError("Некорректный file_b64") from exc
        parsed = parse_sout_simple_csv(raw)
        parsed_rows = parsed.get("rows") or []
        parse_meta = {"columns": parsed.get("columns") or [], "source": "upload"}
    elif body.use_stub_file or body.source_type in ("csv", "stub"):
        stub = load_sout_import_stub_file()
        parsed_rows = stub.get("rows") or []
        parse_meta = {
            "columns": stub.get("columns") or [],
            "source": stub.get("source", "stub"),
        }
    row = SoutImportJobModel(
        organization_id=org_id,
        owner_user_id=ctx.user_id,
        title=body.title,
        status="mapping",
        source_type=body.source_type,
        column_mapping={},
        payload={"rows": parsed_rows, **parse_meta},
    )
    session.add(row)
    await session.commit()
    await session.refresh(row)
    return _import_job_json(row)


@router.get("/orgs/{org_id}/sout/imports/{job_id}")
async def get_sout_import(
    org_id: UUID,
    job_id: UUID,
    session: AsyncSession = Depends(get_session),
    ctx: OrgAccessContext = Depends(require_org_access),
    _=Depends(require_module("M11")),
):
    row = await _require_import_job(
        session, org_id=org_id, job_id=job_id, owner_user_id=ctx.user_id
    )
    return _import_job_json(row)


@router.patch("/orgs/{org_id}/sout/imports/{job_id}/mapping")
async def patch_sout_import_mapping(
    org_id: UUID,
    job_id: UUID,
    body: SoutImportMappingBody,
    session: AsyncSession = Depends(get_session),
    ctx: OrgAccessContext = Depends(require_org_access),
    _=Depends(require_module("M11")),
):
    row = await _require_import_job(
        session, org_id=org_id, job_id=job_id, owner_user_id=ctx.user_id
    )
    if row.status not in ("mapping", "ready"):
        raise AppError("Импорт уже зафиксирован")
    row.column_mapping = body.column_mapping
    row.status = "ready"
    await session.commit()
    await session.refresh(row)
    return _import_job_json(row)


@router.post("/orgs/{org_id}/sout/imports/{job_id}/commit")
async def commit_sout_import(
    org_id: UUID,
    job_id: UUID,
    session: AsyncSession = Depends(get_session),
    ctx: OrgAccessContext = Depends(require_org_access),
    _=Depends(require_module("M11")),
):
    row = await _require_import_job(
        session, org_id=org_id, job_id=job_id, owner_user_id=ctx.user_id
    )
    if row.status != "ready":
        raise AppError("Сначала сохраните column_mapping")
    if not row.column_mapping:
        raise AppError("Пустой column_mapping")
    raw_rows = row.payload.get("rows") or []
    if not raw_rows:
        raise AppError("Нет строк для импорта: загрузите CSV или use_stub_file")
    created = 0
    for i, raw in enumerate(raw_rows):
        src = map_sout_row(raw, row.column_mapping)
        number = str(src.get("workplace_number") or f"import-{i + 1}")
        wp = SoutWorkplaceModel(
            organization_id=org_id,
            owner_user_id=ctx.user_id,
            title=str(src.get("title") or f"Место {number}"),
            status="active",
            payload={"import_job_id": str(job_id)},
            workplace_number=number,
            factor_group=coerce_sout_int(src.get("factor_group")),
            assessment_class=coerce_sout_int(src.get("assessment_class")),
        )
        session.add(wp)
        created += 1
    row.status = "committed"
    row.payload = {**row.payload, "committed_count": created}
    await session.commit()
    return {"job_id": str(job_id), "status": row.status, "workplaces_created": created}


@router.get("/orgs/{org_id}/sout/export/fgis-xml")
async def export_fgis_xml(
    org_id: UUID,
    session: AsyncSession = Depends(get_session),
    ctx: OrgAccessContext = Depends(require_org_access),
    _=Depends(require_module("M11")),
):
    org_r = await session.execute(select(OrganizationModel).where(OrganizationModel.id == org_id))
    org = org_r.scalar_one_or_none()
    if not org:
        raise NotFoundError("Организация не найдена")
    r = await session.execute(
        select(SoutWorkplaceModel).where(
            SoutWorkplaceModel.organization_id == org_id,
            SoutWorkplaceModel.owner_user_id == ctx.user_id,
        )
    )
    workplaces = [_workplace_json(x) for x in r.scalars()]
    content = build_fgis_xml(workplaces, organization_name=org.name)
    filename = f"sout-fgis-{org_id}-{uuid4().hex[:8]}.xml"
    return Response(
        content=content,
        media_type="application/xml",
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )


def _workplace_export_context(*, org_id: UUID, workplace: SoutWorkplaceModel) -> dict:
    return {
        "title": f"СОУТ: {workplace.title}",
        "workplace_title": workplace.title,
        "organization_id": str(org_id),
        "workplace_id": str(workplace.id),
        "workplace_number": workplace.workplace_number,
        "factor_group": workplace.factor_group,
        "assessment_class": workplace.assessment_class,
        "status": workplace.status,
        "employee_id": str(workplace.employee_id) if workplace.employee_id else None,
    }


def _export_payload(org_id: UUID, template_code: str, file_ref) -> dict:
    return {
        "template_code": template_code,
        "file_id": str(file_ref.id),
        "size_bytes": file_ref.size_bytes,
        "mime_type": file_ref.mime_type,
        "download_path": f"/api/v1/orgs/{org_id}/files/{file_ref.id}",
    }


@router.post("/orgs/{org_id}/sout/{workplace_id}/documents/word")
async def sout_workplace_word(
    org_id: UUID,
    workplace_id: UUID,
    session: AsyncSession = Depends(get_session),
    ctx: OrgAccessContext = Depends(require_org_access),
    _=Depends(require_module("M11")),
):
    workplace = await _require_workplace(
        session, org_id=org_id, workplace_id=workplace_id, owner_user_id=ctx.user_id
    )
    template_code = "sout.workplace_word"
    context = _workplace_export_context(org_id=org_id, workplace=workplace)
    file_access = FileAccessService()
    file_ref = await file_access.save_rendered_document(
        session,
        template_code=template_code,
        owner_user_id=ctx.user_id,
        organization_id=org_id,
        context=context,
    )
    await session.commit()
    return _export_payload(org_id, template_code, file_ref)


@router.post("/orgs/{org_id}/sout/{workplace_id}/documents/excel")
async def sout_workplace_excel(
    org_id: UUID,
    workplace_id: UUID,
    session: AsyncSession = Depends(get_session),
    ctx: OrgAccessContext = Depends(require_org_access),
    _=Depends(require_module("M11")),
):
    workplace = await _require_workplace(
        session, org_id=org_id, workplace_id=workplace_id, owner_user_id=ctx.user_id
    )
    template_code = "sout.workplace_xlsx"
    context = _workplace_export_context(org_id=org_id, workplace=workplace)
    file_access = FileAccessService()
    file_ref = await file_access.save_rendered_document(
        session,
        template_code=template_code,
        owner_user_id=ctx.user_id,
        organization_id=org_id,
        context=context,
    )
    await session.commit()
    return _export_payload(org_id, template_code, file_ref)
