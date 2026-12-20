"""Сценарии М09: карточка, календарь, массовая запись, контекст выгрузки."""

from __future__ import annotations

from datetime import date
from typing import Any
from uuid import UUID, uuid4

from common.exceptions.errors import AppError, NotFoundError
from domain.vaccination.ports import AbstractVaccinationStore
from domain.vaccination.records import VaccinationEventRecord
from domain.vaccination.vaccination_logic import (
    RECORD_STATUSES,
    build_month_calendar,
    effective_record_status,
)


def event_json(row: VaccinationEventRecord) -> dict[str, Any]:
    effective = effective_record_status(
        record_status=row.record_status,
        next_due_date=row.next_due_date,
    )
    return {
        "id": str(row.id),
        "title": row.title,
        "status": row.status,
        "employee_id": str(row.employee_id) if row.employee_id else None,
        "vaccine_code": row.vaccine_code,
        "event_date": row.event_date.isoformat() if row.event_date else None,
        "record_status": row.record_status,
        "effective_record_status": effective,
        "next_due_date": row.next_due_date.isoformat() if row.next_due_date else None,
        "dose_number": row.dose_number,
        "schedule_year": row.schedule_year,
        "payload": row.payload,
    }


class VaccinationService:
    def __init__(self, store: AbstractVaccinationStore) -> None:
        self._store = store

    async def require_event(
        self, *, org_id: UUID, event_id: UUID, owner_user_id: UUID
    ) -> VaccinationEventRecord:
        row = await self._store.get_owned_event(
            org_id=org_id, event_id=event_id, owner_user_id=owner_user_id
        )
        if row is None:
            raise NotFoundError("Событие прививки не найдено")
        return row

    async def require_employee(self, *, org_id: UUID, employee_id: UUID):
        emp = await self._store.get_org_employee(org_id=org_id, employee_id=employee_id)
        if emp is None:
            raise NotFoundError("Работник не найден")
        return emp

    async def patch_event(
        self,
        *,
        org_id: UUID,
        event_id: UUID,
        owner_user_id: UUID,
        title: str | None = None,
        status: str | None = None,
        vaccine_code: str | None = None,
        event_date: date | None = None,
        record_status: str | None = None,
        next_due_date: date | None = None,
        dose_number: int | None = None,
        schedule_year: int | None = None,
        employee_id: UUID | None = None,
        payload: dict | None = None,
    ) -> dict[str, Any]:
        row = await self.require_event(
            org_id=org_id, event_id=event_id, owner_user_id=owner_user_id
        )
        if record_status is not None and record_status not in RECORD_STATUSES:
            raise AppError(f"Недопустимый record_status: {record_status}")
        if employee_id is not None:
            await self.require_employee(org_id=org_id, employee_id=employee_id)
            row.employee_id = employee_id
        if title is not None:
            row.title = title
        if status is not None:
            row.status = status
        if vaccine_code is not None:
            row.vaccine_code = vaccine_code
        if event_date is not None:
            row.event_date = event_date
        if record_status is not None:
            row.record_status = record_status
        if next_due_date is not None:
            row.next_due_date = next_due_date
        if dose_number is not None:
            row.dose_number = dose_number
        if schedule_year is not None:
            row.schedule_year = schedule_year
        if payload is not None:
            row.payload = payload
        saved = await self._store.save_event(row)
        await self._store.commit()
        return event_json(saved)

    async def calendar(self, *, org_id: UUID, owner_user_id: UUID, year: int) -> dict[str, Any]:
        events = [
            event_json(x)
            for x in await self._store.list_owned_events(org_id=org_id, owner_user_id=owner_user_id)
        ]
        return {"year": year, "months": build_month_calendar(events, year=year)}

    async def employee_card(
        self, *, org_id: UUID, owner_user_id: UUID, employee_id: UUID
    ) -> dict[str, Any]:
        emp = await self.require_employee(org_id=org_id, employee_id=employee_id)
        events = [
            event_json(x)
            for x in await self._store.list_owned_events(
                org_id=org_id, owner_user_id=owner_user_id, employee_id=employee_id
            )
        ]
        overdue = [e for e in events if e["effective_record_status"] == "overdue"]
        return {
            "employee_id": str(employee_id),
            "full_name": emp.full_name,
            "events": events,
            "overdue_count": len(overdue),
        }

    async def overdue(self, *, org_id: UUID, owner_user_id: UUID) -> dict[str, Any]:
        items = []
        for row in await self._store.list_owned_events(org_id=org_id, owner_user_id=owner_user_id):
            data = event_json(row)
            if data["effective_record_status"] == "overdue":
                items.append(data)
        return {"items": items, "count": len(items)}

    async def bulk_create(
        self,
        *,
        org_id: UUID,
        owner_user_id: UUID,
        visit_title: str,
        schedule_year: int | None,
        entries: list[dict[str, Any]],
    ) -> dict[str, Any]:
        created: list[dict[str, Any]] = []
        year = schedule_year or entries[0]["event_date"].year
        for entry in entries:
            if entry["record_status"] not in RECORD_STATUSES:
                raise AppError(f"Недопустимый record_status: {entry['record_status']}")
            await self.require_employee(org_id=org_id, employee_id=entry["employee_id"])
            record = VaccinationEventRecord(
                id=uuid4(),
                title=f"{visit_title}: {entry['vaccine_code']}",
                status="active",
                employee_id=entry["employee_id"],
                vaccine_code=entry["vaccine_code"],
                event_date=entry["event_date"],
                record_status=entry["record_status"],
                next_due_date=entry.get("next_due_date"),
                dose_number=entry.get("dose_number"),
                schedule_year=year,
                payload={},
            )
            saved = await self._store.add_event(
                org_id=org_id, owner_user_id=owner_user_id, record=record
            )
            created.append(event_json(saved))
        await self._store.commit()
        return {"created_count": len(created), "items": created}

    async def export_context(
        self, *, org_id: UUID, event_id: UUID, owner_user_id: UUID
    ) -> dict[str, Any]:
        event = await self.require_event(
            org_id=org_id, event_id=event_id, owner_user_id=owner_user_id
        )
        employee_name = ""
        if event.employee_id is not None:
            emp = await self._store.get_org_employee(org_id=org_id, employee_id=event.employee_id)
            if emp is not None:
                employee_name = emp.full_name
        data = event_json(event)
        return {
            "title": f"Прививка: {event.title}",
            "organization_id": str(org_id),
            "event_id": str(event.id),
            "employee_id": data["employee_id"] or "",
            "employee_name": employee_name,
            "vaccine_code": event.vaccine_code,
            "event_date": data["event_date"] or "",
            "record_status": data["effective_record_status"],
            "next_due_date": data["next_due_date"] or "",
            "dose_number": event.dose_number if event.dose_number is not None else "",
            "schedule_year": event.schedule_year if event.schedule_year is not None else "",
        }
