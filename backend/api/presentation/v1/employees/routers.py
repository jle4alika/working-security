from __future__ import annotations

from datetime import date
from uuid import UUID

from fastapi import APIRouter, Depends, Query
from pydantic import BaseModel, Field
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from common.exceptions.errors import AppError, NotFoundError
from domains.ot.infrastructure.persistence.employee_import_jobs import (
    create_employee_import_job,
    import_job_json,
    require_employee_import_job,
)
from domains.ot.infrastructure.models import (
    DepartmentModel,
    EmployeeModel,
)
from domains.ot.infrastructure.persistence.file_access import FileAccessService
from domains.ot.infrastructure.persistence.timesheet_query import SqlAlchemyTimesheetQueryPort
from infrastructure.postgres.session import get_session
from presentation.v1.dependencies.module_access import require_module
from presentation.v1.dependencies.org_access import OrgAccessContext, require_org_access

router = APIRouter(tags=["employees"])


class EmployeeBody(BaseModel):
    full_name: str = Field(min_length=1)
    position_title: str = ""
    department_id: UUID | None = None
    meta: dict = Field(default_factory=dict)


class EmployeePatchBody(BaseModel):
    full_name: str | None = Field(default=None, min_length=1)
    position_title: str | None = None
    department_id: UUID | None = None
    meta: dict | None = None
    archived: bool | None = None


class DepartmentBody(BaseModel):
    name: str = Field(min_length=1, max_length=255)


class DepartmentPatchBody(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=255)


class EmployeeImportCreateBody(BaseModel):
    title: str = Field(min_length=1, max_length=512)
    source_type: str = Field(default="1c_zup", max_length=32)
    file_b64: str | None = Field(
        default=None,
        description="Необязательное содержимое файла (base64); парсер 1С — заглушка",
    )


def _employee_json(e: EmployeeModel, *, duplicate_warning: bool = False) -> dict:
    return {
        "id": str(e.id),
        "full_name": e.full_name,
        "position_title": e.position_title,
        "department_id": str(e.department_id) if e.department_id else None,
        "meta": e.meta,
        "archived": bool((e.meta or {}).get("archived")),
        "duplicate_warning": duplicate_warning,
    }


async def _duplicate_name(
    session: AsyncSession, *, org_id: UUID, full_name: str, exclude_id: UUID | None = None
) -> bool:
    q = (
        select(func.count())
        .select_from(EmployeeModel)
        .where(
            EmployeeModel.organization_id == org_id,
            func.lower(EmployeeModel.full_name) == full_name.strip().lower(),
        )
    )
    if exclude_id:
        q = q.where(EmployeeModel.id != exclude_id)
    count = (await session.execute(q)).scalar_one()
    return int(count) > 0


async def _require_department(
    session: AsyncSession, org_id: UUID, department_id: UUID
) -> DepartmentModel:
    r = await session.execute(
        select(DepartmentModel).where(
            DepartmentModel.id == department_id,
            DepartmentModel.organization_id == org_id,
        )
    )
    d = r.scalar_one_or_none()
    if not d:
        raise NotFoundError("Подразделение не найдено")
    return d


async def _require_employee(
    session: AsyncSession, org_id: UUID, employee_id: UUID
) -> EmployeeModel:
    r = await session.execute(
        select(EmployeeModel).where(
            EmployeeModel.id == employee_id,
            EmployeeModel.organization_id == org_id,
        )
    )
    e = r.scalar_one_or_none()
    if not e:
        raise NotFoundError("Работник не найден")
    return e


@router.get("/orgs/{org_id}/employees")
async def list_employees(
    org_id: UUID,
    session: AsyncSession = Depends(get_session),
    _=Depends(require_org_access),
    __=Depends(require_module("M05")),
    include_archived: bool = Query(False),
):
    rows = (
        await session.execute(select(EmployeeModel).where(EmployeeModel.organization_id == org_id))
    ).scalars()
    result = []
    for e in rows:
        if not include_archived and (e.meta or {}).get("archived"):
            continue
        result.append(_employee_json(e))
    return result


@router.get("/orgs/{org_id}/employees/{employee_id}")
async def get_employee(
    org_id: UUID,
    employee_id: UUID,
    session: AsyncSession = Depends(get_session),
    _=Depends(require_org_access),
    __=Depends(require_module("M05")),
):
    e = await _require_employee(session, org_id, employee_id)
    return _employee_json(e)


@router.post("/orgs/{org_id}/employees", status_code=201)
async def create_employee(
    org_id: UUID,
    body: EmployeeBody,
    session: AsyncSession = Depends(get_session),
    ctx=Depends(require_org_access),
    __=Depends(require_module("M05")),
):
    if body.department_id is not None:
        await _require_department(session, org_id, body.department_id)
    dup = await _duplicate_name(session, org_id=org_id, full_name=body.full_name)
    e = EmployeeModel(
        organization_id=org_id,
        department_id=body.department_id,
        full_name=body.full_name,
        position_title=body.position_title,
        meta=body.meta,
    )
    session.add(e)
    await session.commit()
    await session.refresh(e)
    return _employee_json(e, duplicate_warning=dup)


@router.patch("/orgs/{org_id}/employees/{employee_id}")
async def patch_employee(
    org_id: UUID,
    employee_id: UUID,
    body: EmployeePatchBody,
    session: AsyncSession = Depends(get_session),
    _=Depends(require_org_access),
    __=Depends(require_module("M05")),
):
    e = await _require_employee(session, org_id, employee_id)
    dup = False
    if body.full_name is not None:
        dup = await _duplicate_name(
            session, org_id=org_id, full_name=body.full_name, exclude_id=employee_id
        )
        e.full_name = body.full_name
    if body.position_title is not None:
        e.position_title = body.position_title
    if body.department_id is not None:
        await _require_department(session, org_id, body.department_id)
        e.department_id = body.department_id
    if body.meta is not None:
        e.meta = body.meta
    if body.archived is not None:
        meta = dict(e.meta or {})
        meta["archived"] = body.archived
        e.meta = meta
    await session.commit()
    await session.refresh(e)
    return _employee_json(e, duplicate_warning=dup)


@router.get("/orgs/{org_id}/employees/{employee_id}/training-eligibility")
async def training_eligibility(
    org_id: UUID,
    employee_id: UUID,
    on_date: date = Query(..., description="Дата планируемого обучения"),
    session: AsyncSession = Depends(get_session),
    _=Depends(require_org_access),
    __=Depends(require_module("M05")),
):
    await _require_employee(session, org_id, employee_id)
    port = SqlAlchemyTimesheetQueryPort(session)
    absent = await port.employee_absent_on(org_id, employee_id, on_date)
    return {
        "employee_id": str(employee_id),
        "on_date": on_date.isoformat(),
        "allowed": not absent,
        "reason": "timesheet_absence" if absent else None,
        "port": "TimesheetQueryPort",
        "port_impl": "database",
    }


@router.get("/orgs/{org_id}/departments")
async def list_departments(
    org_id: UUID,
    session: AsyncSession = Depends(get_session),
    _=Depends(require_org_access),
    __=Depends(require_module("M05")),
):
    rows = (
        await session.execute(
            select(DepartmentModel).where(DepartmentModel.organization_id == org_id)
        )
    ).scalars()
    return [{"id": str(d.id), "name": d.name} for d in rows]


@router.post("/orgs/{org_id}/departments", status_code=201)
async def create_department(
    org_id: UUID,
    body: DepartmentBody,
    session: AsyncSession = Depends(get_session),
    _=Depends(require_org_access),
    __=Depends(require_module("M05")),
):
    d = DepartmentModel(organization_id=org_id, name=body.name)
    session.add(d)
    await session.commit()
    await session.refresh(d)
    return {"id": str(d.id), "name": d.name}


@router.patch("/orgs/{org_id}/departments/{department_id}")
async def patch_department(
    org_id: UUID,
    department_id: UUID,
    body: DepartmentPatchBody,
    session: AsyncSession = Depends(get_session),
    _=Depends(require_org_access),
    __=Depends(require_module("M05")),
):
    r = await session.execute(
        select(DepartmentModel).where(
            DepartmentModel.id == department_id,
            DepartmentModel.organization_id == org_id,
        )
    )
    d = r.scalar_one_or_none()
    if not d:
        raise NotFoundError("Подразделение не найдено")
    if body.name is not None:
        d.name = body.name
    await session.commit()
    await session.refresh(d)
    return {"id": str(d.id), "name": d.name}


@router.post("/orgs/{org_id}/employees/documents/training-journal/excel")
async def training_journal_excel(
    org_id: UUID,
    session: AsyncSession = Depends(get_session),
    ctx: OrgAccessContext = Depends(require_org_access),
    _=Depends(require_module("M05")),
):
    """Заглушка журнала инструктажей Excel (реестр работников организации)."""
    emps_r = await session.execute(
        select(EmployeeModel).where(EmployeeModel.organization_id == org_id)
    )
    employees = [
        {
            "full_name": e.full_name,
            "position_title": e.position_title or "",
            "note": "",
        }
        for e in emps_r.scalars().all()
    ]
    template_code = "training.training_journal_xlsx"
    context = {
        "title": "Журнал регистрации инструктажей",
        "organization_id": str(org_id),
        "employees": employees,
    }
    file_access = FileAccessService()
    file_ref = await file_access.save_rendered_document(
        session,
        template_code=template_code,
        owner_user_id=ctx.user_id,
        organization_id=org_id,
        context=context,
    )
    await session.commit()
    return {
        "template_code": template_code,
        "file_id": str(file_ref.id),
        "size_bytes": file_ref.size_bytes,
        "mime_type": file_ref.mime_type,
        "download_path": f"/api/v1/orgs/{org_id}/files/{file_ref.id}",
    }


@router.post("/orgs/{org_id}/employees/import", status_code=202)
async def create_employee_import(
    org_id: UUID,
    body: EmployeeImportCreateBody,
    session: AsyncSession = Depends(get_session),
    ctx: OrgAccessContext = Depends(require_org_access),
    _=Depends(require_module("M05")),
):
    if body.source_type not in ("1c_zup", "excel"):
        raise AppError(f"Неподдерживаемый source_type: {body.source_type}")
    import_type = "zup_employees" if body.source_type == "1c_zup" else "employees_excel"
    row = await create_employee_import_job(
        session,
        org_id=org_id,
        owner_user_id=ctx.user_id,
        import_type=import_type,
        title=body.title,
        file_b64=body.file_b64,
        allow_empty_file=True,
    )
    return import_job_json(row, import_type=import_type)


@router.get("/orgs/{org_id}/employees/import/{job_id}")
async def get_employee_import(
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
