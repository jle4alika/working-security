"""Пульт М15: задачи из доменных событий (in-process / fallback Rabbit)."""

from __future__ import annotations

from typing import Any
from uuid import UUID

from infrastructure.events.in_process_bus import get_in_process_bus
from infrastructure.postgres.session import null_pool_session_maker
from infrastructure.rabbitmq.queue_names import QUEUE_INCIDENT_CREATED, QUEUE_WORK_PERMIT_ISSUED
from domains.ot.infrastructure.persistence.cockpit_read_model import append_event_task


async def _handle_incident_created(envelope: dict[str, Any]) -> None:
    owner = envelope.get("owner_user_id")
    case_id = envelope.get("case_id")
    if not owner or not case_id:
        return
    title = "Происшествие"
    kind = envelope.get("case_kind")
    if kind:
        title = f"Происшествие ({kind})"
    async with null_pool_session_maker() as session:
        await append_event_task(
            session,
            user_id=UUID(str(owner)),
            task={
                "id": str(case_id),
                "kind": "incident",
                "title": title,
                "status": "open",
                "organization_id": envelope.get("organization_id"),
            },
        )
        await session.commit()


async def _handle_work_permit_issued(envelope: dict[str, Any]) -> None:
    owner = envelope.get("owner_user_id")
    permit_id = envelope.get("permit_id")
    if not owner or not permit_id:
        return
    async with null_pool_session_maker() as session:
        await append_event_task(
            session,
            user_id=UUID(str(owner)),
            task={
                "id": str(permit_id),
                "kind": "work_permit",
                "title": "Выдан наряд-допуск",
                "status": "open",
                "organization_id": envelope.get("organization_id"),
            },
        )
        await session.commit()


_handlers_registered = False


def register_cockpit_event_handlers() -> None:
    global _handlers_registered
    if _handlers_registered:
        return
    bus = get_in_process_bus()
    bus.subscribe(QUEUE_INCIDENT_CREATED, _handle_incident_created)
    bus.subscribe(QUEUE_WORK_PERMIT_ISSUED, _handle_work_permit_issued)
    _handlers_registered = True
