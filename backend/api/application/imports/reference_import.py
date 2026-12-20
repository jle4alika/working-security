"""Сценарии validate/apply admin-импорта справочников."""

from __future__ import annotations

from typing import Any
from uuid import UUID

from application.imports.ports import AbstractEditionLookup, AbstractReferenceImportJobs
from common.exceptions.errors import AppError, NotFoundError
from domain.imports.reference_kinds import DEMO_JSON_KINDS, resolve_reference_import_kind
from domain.imports.reference_payload import validate_demo_payload


def validate_parsed_payload(kind: str, payload: Any) -> dict[str, Any]:
    resolved = resolve_reference_import_kind(kind)
    errors, summary = validate_demo_payload(resolved, payload)
    summary = {**summary, "kind": resolved, "demo_parser": resolved in DEMO_JSON_KINDS}
    return {"valid": not errors, "errors": errors, "summary": summary}


async def resolve_edition_id(
    editions: AbstractEditionLookup,
    *,
    edition_code: str | None,
    edition_version: str | None,
    required: bool,
) -> UUID | None:
    code = (edition_code or "").strip()
    version = (edition_version or "").strip()
    if not code and not version:
        if required:
            raise AppError("Для apply нужны edition_code и edition_version")
        return None
    if not code or not version:
        raise AppError("Укажите пару edition_code и edition_version")
    edition_id = await editions.find_id(code, version)
    if edition_id is None:
        raise AppError("Редакция справочника не найдена")
    return edition_id


async def apply_parsed_payload(
    *,
    kind: str,
    payload: Any,
    actor_user_id: UUID,
    edition_id: UUID,
    jobs: AbstractReferenceImportJobs,
) -> Any:
    report = validate_parsed_payload(kind, payload)
    status = "done" if report["valid"] else "partial_failed"
    stored_payload: dict[str, Any] = {}
    if report["valid"] and isinstance(payload, dict):
        stored_payload = payload
    resolved = resolve_reference_import_kind(kind)
    demo_committed = resolved in DEMO_JSON_KINDS and report["valid"]
    stats = {
        **report["summary"],
        "committed_to_target": demo_committed,
        "note": (
            "Демо: снимок в reference_import_jobs.payload; целевые нормативные таблицы не трогаем"
            if demo_committed
            else "Каркас: целевые таблицы не заполняются до схем заказчика"
        ),
    }
    return await jobs.create(
        actor_user_id=actor_user_id,
        kind=resolve_reference_import_kind(kind),
        edition_id=edition_id,
        status=status,
        errors=report["errors"],
        stats=stats,
        payload=stored_payload,
    )


def job_to_response(row: Any) -> dict[str, Any]:
    finished = getattr(row, "updated_at", None)
    return {
        "id": str(row.id),
        "status": row.status,
        "kind": row.kind,
        "edition_id": str(row.edition_id) if row.edition_id else None,
        "errors": row.errors or [],
        "stats": row.stats or {},
        "finished_at": finished.isoformat() if finished else None,
    }


async def get_job_or_404(jobs: AbstractReferenceImportJobs, job_id: UUID) -> dict[str, Any]:
    row = await jobs.get(job_id)
    if row is None:
        raise NotFoundError("Задание импорта не найдено")
    return job_to_response(row)
