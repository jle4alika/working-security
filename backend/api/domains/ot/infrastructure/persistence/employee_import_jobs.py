from __future__ import annotations

import base64
import json
from pathlib import Path
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from application.employees.materialize_import import materialize_parsed_employees
from common.exceptions.errors import AppError, NotFoundError
from domain.employees.registry import ImportEmployeeRow
from domains.ot.infrastructure.models import EmployeeImportJobModel
from domains.ot.infrastructure.persistence.employee_registry import SqlEmployeeRegistry
from infrastructure.importers.zup_employees import parse_employees_1c

_SCHEMA_DIR = Path(__file__).resolve().parents[4] / "data" / "import_schemas"


def import_job_json(row: EmployeeImportJobModel, *, import_type: str | None = None) -> dict:
    resolved_type = import_type or (row.payload or {}).get("import_type") or row.source_type
    return {
        "job_id": str(row.id),
        "id": str(row.id),
        "import_type": resolved_type,
        "title": row.title,
        "status": row.status,
        "source_type": row.source_type,
        "payload": row.payload,
    }


async def require_employee_import_job(
    session: AsyncSession,
    *,
    org_id: UUID,
    job_id: UUID,
    owner_user_id: UUID,
) -> EmployeeImportJobModel:
    r = await session.execute(
        select(EmployeeImportJobModel).where(
            EmployeeImportJobModel.id == job_id,
            EmployeeImportJobModel.organization_id == org_id,
            EmployeeImportJobModel.owner_user_id == owner_user_id,
        )
    )
    row = r.scalar_one_or_none()
    if not row:
        raise NotFoundError("Задача импорта не найдена")
    return row


def _registry_rows(employees: object) -> list[ImportEmployeeRow]:
    """Поля, которые парсер уже положил в строку. Табельный номер — ключ обновления."""

    if not isinstance(employees, list):
        return []
    rows: list[ImportEmployeeRow] = []
    for item in employees:
        if not isinstance(item, dict):
            continue
        full_name = str(item.get("full_name") or "").strip()
        if not full_name:
            continue
        raw_department = item.get("department_name")
        department_name = str(raw_department).strip() if raw_department else ""
        raw_external = item.get("tab_number") or item.get("external_id")
        external_id = str(raw_external).strip() if raw_external else ""
        raw_birth = item.get("birth_date")
        birth_date = str(raw_birth).strip() if raw_birth else ""
        rows.append(
            ImportEmployeeRow(
                full_name=full_name,
                position_title=str(item.get("position_title") or "").strip(),
                department_name=department_name or None,
                external_id=external_id or None,
                birth_date=birth_date or None,
            )
        )
    return rows


def _decode_file_b64(file_b64: str) -> bytes:
    try:
        return base64.b64decode(file_b64, validate=True)
    except Exception as exc:
        raise AppError("Некорректный file_b64") from exc


def _load_employees_excel_schema() -> dict:
    path = _SCHEMA_DIR / "employees_excel.json"
    if not path.is_file():
        raise AppError("Схема импорта не загружена")
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise AppError("Схема импорта не загружена") from exc
    if not isinstance(data, dict) or not data.get("required_columns"):
        raise AppError("Схема импорта не загружена")
    return data


def _parse_upload(*, import_type: str, raw: bytes) -> dict:
    if import_type == "zup_employees":
        parsed = parse_employees_1c(raw, source_type="1c_zup")
        if not parsed.get("employees"):
            note = parsed.get("note", "")
            if note in ("unsupported_or_empty", "empty"):
                raise AppError("Файл не содержит распознанных данных работников")
        return parsed
    if import_type == "employees_excel":
        _load_employees_excel_schema()
        parsed = parse_employees_1c(raw, source_type="excel")
        if not parsed.get("employees"):
            raise AppError("Файл не содержит данных работников по схеме Excel")
        return parsed
    raise NotFoundError("Тип импорта не найден")


async def create_employee_import_job(
    session: AsyncSession,
    *,
    org_id: UUID,
    owner_user_id: UUID,
    import_type: str,
    title: str,
    file_b64: str | None,
    allow_empty_file: bool = False,
) -> EmployeeImportJobModel:
    source_type = "1c_zup" if import_type == "zup_employees" else "excel"
    parsed: dict = {"employees": [], "note": "no_file"}
    if file_b64:
        raw = _decode_file_b64(file_b64)
        parsed = _parse_upload(import_type=import_type, raw=raw)
    elif not allow_empty_file:
        raise AppError("Требуется file_b64")

    status = "queued"
    registry_payload: dict = {}
    rows = _registry_rows(parsed.get("employees"))
    if rows:
        result = await materialize_parsed_employees(
            SqlEmployeeRegistry(session),
            organization_id=org_id,
            rows=rows,
        )
        status = "completed"
        registry_payload = {
            "created_count": len(result.created),
            "updated_count": len(result.updated),
        }

    row = EmployeeImportJobModel(
        organization_id=org_id,
        owner_user_id=owner_user_id,
        title=title,
        status=status,
        source_type=source_type,
        payload={
            "import_type": import_type,
            "parse": parsed,
            "rows_count": len(parsed.get("employees") or []),
            **registry_payload,
        },
    )
    session.add(row)
    await session.commit()
    await session.refresh(row)
    return row
