"""Минимальная read-model пульта М15 (пересчёт-заглушка до полного RecalculateCockpit)."""

from __future__ import annotations

import uuid
from datetime import UTC, date, datetime, timedelta
from typing import Any

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from common.exceptions.errors import ForbiddenError
from domains.ot.infrastructure.models import (
    CockpitSnapshotModel,
    IncidentCaseModel,
    OrganizationModel,
    PrescriptionRoundModel,
    PrescriptionViolationModel,
    TimesheetDayCellModel,
    TrainingSessionModel,
    WorkPermitModel,
)
from domain.prescriptions.round_logic import violation_is_overdue

_DIRECTION_CODES = ("training", "medical", "prescriptions", "audit")
_NO_DATA_WEIGHT_NOTE = "equal_weights_no_config_rules"
_FEED_DAYS = 90
_PAYLOAD_DUE_KEYS = ("next_due_date", "valid_until", "due_date")


def _today() -> date:
    return datetime.now(UTC).date()


def _stub_directions() -> dict[str, Any]:
    return {code: {"value": None, "status": "no_data", "weight": 1} for code in _DIRECTION_CODES}


def _direction_entry(
    *,
    value: int | None,
    empty_reason: str | None = None,
    metrics: dict[str, Any] | None = None,
) -> dict[str, Any]:
    status = "no_data"
    if value is not None:
        if value >= 80:
            status = "ok"
        elif value >= 60:
            status = "warning"
        else:
            status = "attention"
    entry: dict[str, Any] = {"value": value, "status": status, "weight": 1}
    if empty_reason:
        entry["empty_reason"] = empty_reason
    if metrics:
        entry["metrics"] = metrics
    return entry


def _parse_payload_due(payload: dict[str, Any] | None) -> date | None:
    if not payload:
        return None
    for key in _PAYLOAD_DUE_KEYS:
        raw = payload.get(key)
        if not raw:
            continue
        if isinstance(raw, date):
            return raw
        if isinstance(raw, str):
            try:
                return date.fromisoformat(raw[:10])
            except ValueError:
                continue
    return None


def _weighted_org_index(directions: dict[str, Any]) -> int | None:
    scored = [
        (d["value"], d.get("weight", 1))
        for d in directions.values()
        if isinstance(d, dict) and d.get("value") is not None
    ]
    if not scored:
        return None
    total_weight = sum(w for _, w in scored)
    if total_weight <= 0:
        return None
    return int(round(sum(v * w for v, w in scored) / total_weight))


async def _violations_by_round(
    session: AsyncSession, round_ids: list[uuid.UUID]
) -> dict[uuid.UUID, list[PrescriptionViolationModel]]:
    if not round_ids:
        return {}
    r = await session.execute(
        select(PrescriptionViolationModel).where(PrescriptionViolationModel.round_id.in_(round_ids))
    )
    grouped: dict[uuid.UUID, list[PrescriptionViolationModel]] = {}
    for v in r.scalars().all():
        grouped.setdefault(v.round_id, []).append(v)
    return grouped


async def _prescription_direction_for_org(
    session: AsyncSession,
    *,
    org_id: uuid.UUID,
    user_id: uuid.UUID,
    today: date,
) -> dict[str, Any]:
    r = await session.execute(
        select(PrescriptionRoundModel).where(
            PrescriptionRoundModel.organization_id == org_id,
            PrescriptionRoundModel.owner_user_id == user_id,
        )
    )
    rounds = list(r.scalars().all())
    if not rounds:
        return _direction_entry(value=None, empty_reason="no_prescription_rounds")
    violations_map = await _violations_by_round(session, [x.id for x in rounds])
    open_violations: list[PrescriptionViolationModel] = []
    overdue = 0
    for _round in rounds:
        for v in violations_map.get(_round.id, []):
            if v.remediated_at is not None:
                continue
            open_violations.append(v)
            if violation_is_overdue(
                due_date=v.due_date, remediated_at=v.remediated_at, today=today
            ):
                overdue += 1
    if not open_violations:
        return _direction_entry(
            value=None,
            empty_reason="no_open_prescription_violations",
            metrics={"round_count": len(rounds)},
        )
    total = len(open_violations)
    value = int(round(100 * (1 - overdue / total)))
    return _direction_entry(
        value=value,
        metrics={"open_count": total, "overdue_count": overdue},
    )


async def _training_direction_for_org(
    session: AsyncSession,
    *,
    org_id: uuid.UUID,
    user_id: uuid.UUID,
    today: date,
) -> dict[str, Any]:
    r = await session.execute(
        select(TrainingSessionModel).where(
            TrainingSessionModel.organization_id == org_id,
            TrainingSessionModel.owner_user_id == user_id,
        )
    )
    sessions = list(r.scalars().all())
    block_metrics = await _timesheet_training_block_metrics(session, org_id=org_id, today=today)

    with_due: list[tuple[TrainingSessionModel, date]] = []
    for row in sessions:
        due = _parse_payload_due(row.payload)
        if due is not None:
            with_due.append((row, due))

    if not with_due:
        if not sessions and block_metrics["blocked_employee_days"] == 0:
            return _direction_entry(value=None, empty_reason="no_training_sessions")
        return _direction_entry(
            value=None,
            empty_reason="training_due_dates_not_in_payload",
            metrics={
                "session_count": len(sessions),
                **block_metrics,
            },
        )

    overdue = sum(1 for _, due in with_due if due < today)
    total = len(with_due)
    value = int(round(100 * (1 - overdue / total)))
    return _direction_entry(
        value=value,
        metrics={
            "tracked_session_count": total,
            "overdue_count": overdue,
            **block_metrics,
        },
    )


async def _timesheet_training_block_metrics(
    session: AsyncSession, *, org_id: uuid.UUID, today: date
) -> dict[str, int]:
    since = today - timedelta(days=_FEED_DAYS)
    r = await session.execute(
        select(TimesheetDayCellModel).where(
            TimesheetDayCellModel.organization_id == org_id,
            TimesheetDayCellModel.blocks_training.is_(True),
            TimesheetDayCellModel.cell_date >= since,
        )
    )
    cells = list(r.scalars().all())
    employees = {c.employee_id for c in cells}
    return {
        "timesheet_blocks_count": len(cells),
        "blocked_employee_days": len(cells),
        "blocked_employee_count": len(employees),
    }


async def _overdue_prescription_tasks(
    session: AsyncSession,
    *,
    org_id: uuid.UUID,
    user_id: uuid.UUID,
    today: date,
) -> list[dict[str, Any]]:
    r = await session.execute(
        select(PrescriptionRoundModel).where(
            PrescriptionRoundModel.organization_id == org_id,
            PrescriptionRoundModel.owner_user_id == user_id,
        )
    )
    rounds = {x.id: x for x in r.scalars().all()}
    if not rounds:
        return []
    violations_map = await _violations_by_round(session, list(rounds.keys()))
    tasks: list[dict[str, Any]] = []
    for round_id, violations in violations_map.items():
        round_row = rounds[round_id]
        for v in violations:
            if not violation_is_overdue(
                due_date=v.due_date, remediated_at=v.remediated_at, today=today
            ):
                continue
            tasks.append(
                {
                    "id": str(v.id),
                    "kind": "prescription_overdue",
                    "title": f"Просрочено устранение: {round_row.title}",
                    "status": "open",
                    "organization_id": str(org_id),
                    "source_module": "M02",
                    "due_date": v.due_date.isoformat() if v.due_date else None,
                }
            )
    return tasks


async def _training_overdue_tasks(
    session: AsyncSession,
    *,
    org_id: uuid.UUID,
    user_id: uuid.UUID,
    today: date,
) -> list[dict[str, Any]]:
    r = await session.execute(
        select(TrainingSessionModel).where(
            TrainingSessionModel.organization_id == org_id,
            TrainingSessionModel.owner_user_id == user_id,
        )
    )
    tasks: list[dict[str, Any]] = []
    for row in r.scalars().all():
        due = _parse_payload_due(row.payload)
        if due is None or due >= today:
            continue
        tasks.append(
            {
                "id": f"training-{row.id}",
                "kind": "training_overdue",
                "title": f"Просрочено обучение: {row.title}",
                "status": "open",
                "organization_id": str(org_id),
                "source_module": "M05",
                "due_date": due.isoformat(),
            }
        )
    return tasks


async def _timesheet_block_tasks(
    session: AsyncSession, *, org_id: uuid.UUID, today: date
) -> list[dict[str, Any]]:
    since = today - timedelta(days=7)
    r = await session.execute(
        select(TimesheetDayCellModel).where(
            TimesheetDayCellModel.organization_id == org_id,
            TimesheetDayCellModel.blocks_training.is_(True),
            TimesheetDayCellModel.cell_date >= since,
        )
    )
    tasks: list[dict[str, Any]] = []
    for cell in r.scalars().all():
        tasks.append(
            {
                "id": f"timesheet-block-{cell.employee_id}-{cell.cell_date.isoformat()}",
                "kind": "timesheet_blocks_training",
                "title": "Табель блокирует назначение обучения",
                "status": "open",
                "organization_id": str(org_id),
                "source_module": "M07",
                "due_date": cell.cell_date.isoformat(),
                "employee_id": str(cell.employee_id),
            }
        )
    return tasks


async def build_overdue_tasks_for_org(
    session: AsyncSession,
    *,
    org_id: uuid.UUID,
    user_id: uuid.UUID,
    today: date | None = None,
) -> list[dict[str, Any]]:
    today = today or _today()
    tasks: list[dict[str, Any]] = []
    tasks.extend(
        await _overdue_prescription_tasks(session, org_id=org_id, user_id=user_id, today=today)
    )
    tasks.extend(
        await _training_overdue_tasks(session, org_id=org_id, user_id=user_id, today=today)
    )
    tasks.extend(await _timesheet_block_tasks(session, org_id=org_id, today=today))
    return tasks


def merge_cockpit_tasks(
    snap: CockpitSnapshotModel | None,
    organizations: list[OrganizationModel],
    overdue_tasks: list[dict[str, Any]] | None = None,
) -> list[dict[str, Any]]:
    event_tasks = list(snap.event_tasks) if snap and snap.event_tasks else []
    derived = list(overdue_tasks or [])
    merged = event_tasks + derived
    if merged:
        return merged
    return _stub_tasks(organizations)


def _stub_tasks(organizations: list[OrganizationModel]) -> list[dict[str, Any]]:
    if not organizations:
        return [
            {
                "id": str(uuid.uuid4()),
                "kind": "onboarding",
                "title": "Добавьте организацию для сводки пульта",
                "status": "open",
                "organization_id": None,
            }
        ]
    org_id = str(organizations[0].id)
    return [
        {
            "id": str(uuid.uuid4()),
            "kind": "overdue_sources",
            "title": "Просрочки М02/М05/М07: нет данных",
            "status": "no_data",
            "organization_id": org_id,
        }
    ]


async def list_user_organizations(
    session: AsyncSession, user_id: uuid.UUID
) -> list[OrganizationModel]:
    r = await session.execute(
        select(OrganizationModel).where(OrganizationModel.owner_user_id == user_id)
    )
    return list(r.scalars().all())


async def require_owned_organization(
    session: AsyncSession, *, user_id: uuid.UUID, organization_id: uuid.UUID
) -> OrganizationModel:
    r = await session.execute(
        select(OrganizationModel).where(
            OrganizationModel.id == organization_id,
            OrganizationModel.owner_user_id == user_id,
        )
    )
    row = r.scalar_one_or_none()
    if row is None:
        raise ForbiddenError("Организация не найдена или недоступна")
    return row


async def get_or_create_snapshot(session: AsyncSession, user_id: uuid.UUID) -> CockpitSnapshotModel:
    r = await session.execute(
        select(CockpitSnapshotModel).where(CockpitSnapshotModel.user_id == user_id)
    )
    snap = r.scalar_one_or_none()
    if snap:
        return snap
    snap = CockpitSnapshotModel(user_id=user_id, global_index=0, directions={}, event_tasks=[])
    session.add(snap)
    try:
        await session.flush()
    except IntegrityError:
        await session.rollback()
        r = await session.execute(
            select(CockpitSnapshotModel).where(CockpitSnapshotModel.user_id == user_id)
        )
        existing = r.scalar_one()
        return existing
    return snap


async def _collect_overdue_tasks(
    session: AsyncSession, user_id: uuid.UUID, organizations: list[OrganizationModel]
) -> list[dict[str, Any]]:
    today = _today()
    tasks: list[dict[str, Any]] = []
    for org in organizations:
        tasks.extend(
            await build_overdue_tasks_for_org(session, org_id=org.id, user_id=user_id, today=today)
        )
    return tasks


async def materialize_stub_summary(session: AsyncSession, user_id: uuid.UUID) -> dict[str, Any]:
    organizations = await list_user_organizations(session, user_id)
    snap = await get_or_create_snapshot(session, user_id)
    directions = snap.directions if snap.directions else _stub_directions()
    if not snap.directions:
        snap.directions = directions
        snap.global_index = 0
    overdue_tasks = await _collect_overdue_tasks(session, user_id, organizations)
    tasks = merge_cockpit_tasks(snap, organizations, overdue_tasks)
    await session.commit()
    return {
        "global_index": snap.global_index,
        "directions": snap.directions,
        "weights_note": _NO_DATA_WEIGHT_NOTE,
        "tasks": tasks,
        "snapshot_updated": True,
    }


async def materialize_stub_tasks(session: AsyncSession, user_id: uuid.UUID) -> dict[str, Any]:
    organizations = await list_user_organizations(session, user_id)
    snap = await get_or_create_snapshot(session, user_id)
    overdue_tasks = await _collect_overdue_tasks(session, user_id, organizations)
    await session.commit()
    return {"tasks": merge_cockpit_tasks(snap, organizations, overdue_tasks)}


async def materialize_org_radar(
    session: AsyncSession, user_id: uuid.UUID, org_id: uuid.UUID
) -> dict[str, Any]:
    today = _today()
    prescriptions = await _prescription_direction_for_org(
        session, org_id=org_id, user_id=user_id, today=today
    )
    training = await _training_direction_for_org(
        session, org_id=org_id, user_id=user_id, today=today
    )
    medical = _direction_entry(value=None, empty_reason="medical_overdue_not_computed")
    audit = _direction_entry(value=None, empty_reason="audit_overdue_not_computed")
    directions = {
        "training": training,
        "medical": medical,
        "prescriptions": prescriptions,
        "audit": audit,
    }
    problems: list[dict[str, Any]] = []
    if prescriptions.get("metrics", {}).get("overdue_count"):
        problems.append(
            {
                "kind": "prescription_overdue",
                "count": prescriptions["metrics"]["overdue_count"],
                "severity": "high",
            }
        )
    if training.get("metrics", {}).get("overdue_count"):
        problems.append(
            {
                "kind": "training_overdue",
                "count": training["metrics"]["overdue_count"],
                "severity": "medium",
            }
        )
    block_count = training.get("metrics", {}).get("timesheet_blocks_count", 0)
    if block_count:
        problems.append(
            {
                "kind": "timesheet_blocks_training",
                "count": block_count,
                "severity": "medium",
            }
        )
    org_index = _weighted_org_index(directions)
    await session.commit()
    return {
        "organization_id": str(org_id),
        "global_index": org_index,
        "directions": directions,
        "weights_note": _NO_DATA_WEIGHT_NOTE,
        "problems": problems,
        "expense_forecast": {
            "status": "no_data",
            "empty_reason": "expense_forecast_not_implemented",
        },
    }


async def materialize_feed(
    session: AsyncSession,
    user_id: uuid.UUID,
    *,
    org_id: uuid.UUID | None = None,
) -> dict[str, Any]:
    today = _today()
    # created_at в БД — timestamp without time zone, asyncpg не принимает aware datetime.
    cutoff = (datetime.now(UTC) - timedelta(days=_FEED_DAYS)).replace(tzinfo=None)
    organizations = await list_user_organizations(session, user_id)
    org_ids = [org.id for org in organizations]
    if org_id is not None:
        org_ids = [org_id]
    if not org_ids:
        await session.commit()
        return {"days": _FEED_DAYS, "events": [], "empty_reason": "no_organizations"}

    events: list[dict[str, Any]] = []

    inc_q = select(IncidentCaseModel).where(
        IncidentCaseModel.owner_user_id == user_id,
        IncidentCaseModel.organization_id.in_(org_ids),
        IncidentCaseModel.created_at >= cutoff,
    )
    r = await session.execute(inc_q)
    for row in r.scalars().all():
        occurred = row.incident_date or (row.created_at.date() if row.created_at else today)
        events.append(
            {
                "id": str(row.id),
                "occurred_at": datetime.combine(
                    occurred, datetime.min.time(), tzinfo=UTC
                ).isoformat(),
                "kind": "incident",
                "title": row.title,
                "organization_id": str(row.organization_id),
            }
        )

    permit_q = select(WorkPermitModel).where(
        WorkPermitModel.owner_user_id == user_id,
        WorkPermitModel.organization_id.in_(org_ids),
        WorkPermitModel.created_at >= cutoff,
    )
    r = await session.execute(permit_q)
    for row in r.scalars().all():
        events.append(
            {
                "id": str(row.id),
                "occurred_at": row.created_at.isoformat() if row.created_at else cutoff.isoformat(),
                "kind": "work_permit",
                "title": row.title,
                "organization_id": str(row.organization_id),
            }
        )

    round_q = select(PrescriptionRoundModel).where(
        PrescriptionRoundModel.owner_user_id == user_id,
        PrescriptionRoundModel.organization_id.in_(org_ids),
    )
    r = await session.execute(round_q)
    rounds = list(r.scalars().all())
    violations_map = await _violations_by_round(session, [x.id for x in rounds])
    for round_row in rounds:
        for v in violations_map.get(round_row.id, []):
            if v.due_date is None:
                continue
            if v.due_date < today - timedelta(days=_FEED_DAYS):
                continue
            if not violation_is_overdue(
                due_date=v.due_date, remediated_at=v.remediated_at, today=today
            ):
                continue
            events.append(
                {
                    "id": str(v.id),
                    "occurred_at": datetime.combine(
                        v.due_date, datetime.min.time(), tzinfo=UTC
                    ).isoformat(),
                    "kind": "prescription_overdue",
                    "title": f"Просрочено устранение: {round_row.title}",
                    "organization_id": str(round_row.organization_id),
                }
            )

    events.sort(key=lambda e: e["occurred_at"], reverse=True)
    await session.commit()
    return {"days": _FEED_DAYS, "events": events}


async def append_event_task(
    session: AsyncSession,
    *,
    user_id: uuid.UUID,
    task: dict[str, Any],
) -> None:
    snap = await get_or_create_snapshot(session, user_id)
    tasks = list(snap.event_tasks or [])
    task_id = str(task.get("id") or "")
    if task_id and any(str(t.get("id")) == task_id for t in tasks):
        return
    tasks.append(task)
    snap.event_tasks = tasks
