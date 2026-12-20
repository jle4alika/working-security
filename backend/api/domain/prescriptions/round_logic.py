"""Правила обходов и нарушений М02 (без ORM)."""

from __future__ import annotations

from datetime import date, datetime


def violation_is_overdue(
    *, due_date: date | None, remediated_at: datetime | None, today: date
) -> bool:
    if remediated_at is not None or due_date is None:
        return False
    return due_date < today


def round_workflow_status(
    *,
    round_status: str,
    violations: list[tuple[date | None, datetime | None]],
    today: date,
) -> str:
    """Упрощённый workflow: open → overdue | awaiting_remediation → closed."""
    if round_status == "closed":
        return "closed"
    if not violations:
        return "open"
    if any(violation_is_overdue(due_date=d, remediated_at=r, today=today) for d, r in violations):
        return "overdue"
    if all(r is not None for _, r in violations):
        return "ready_to_close"
    return "awaiting_remediation"


def can_close_round(violations: list[tuple[date | None, datetime | None]]) -> bool:
    return bool(violations) and all(remediated_at is not None for _, remediated_at in violations)
