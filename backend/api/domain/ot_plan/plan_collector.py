"""Автосбор пунктов плана из модулей-источников М16."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date
from uuid import UUID


@dataclass
class CollectedPlanItem:
    source_type: str
    source_id: UUID
    title: str
    due_date: date | None
    responsible_employee_id: UUID | None


def collect_from_sources(
    *,
    violations: list[tuple[UUID, str, date | None, UUID | None]],
    open_incidents: list[tuple[UUID, str, date | None]],
    risk_cards: list[tuple[UUID, str]],
    existing_keys: set[tuple[str, UUID]],
) -> list[CollectedPlanItem]:
    items: list[CollectedPlanItem] = []
    for vid, measure, due, emp in violations:
        key = ("prescription", vid)
        if key in existing_keys:
            continue
        title = measure.strip() or "Устранение нарушения"
        items.append(
            CollectedPlanItem(
                source_type="prescription",
                source_id=vid,
                title=title[:512],
                due_date=due,
                responsible_employee_id=emp,
            )
        )
    for iid, case_title, due in open_incidents:
        key = ("incident", iid)
        if key in existing_keys:
            continue
        items.append(
            CollectedPlanItem(
                source_type="incident",
                source_id=iid,
                title=f"Мероприятия по происшествию: {case_title}"[:512],
                due_date=due,
                responsible_employee_id=None,
            )
        )
    for rid, card_title in risk_cards:
        key = ("risk", rid)
        if key in existing_keys:
            continue
        items.append(
            CollectedPlanItem(
                source_type="risk",
                source_id=rid,
                title=f"Снижение риска: {card_title}"[:512],
                due_date=None,
                responsible_employee_id=None,
            )
        )
    return items


def budget_vs_payroll_fraction(
    *,
    planned_kopecks: int,
    payroll_kopecks: int,
    fraction: float = 0.002,
) -> dict[str, int | float | bool]:
    threshold = int(payroll_kopecks * fraction) if payroll_kopecks > 0 else 0
    return {
        "planned_kopecks": planned_kopecks,
        "payroll_kopecks": payroll_kopecks,
        "threshold_kopecks": threshold,
        "meets_tk225_minimum": planned_kopecks >= threshold if threshold else True,
    }
