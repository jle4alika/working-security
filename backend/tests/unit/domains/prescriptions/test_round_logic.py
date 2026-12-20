from datetime import date, datetime

from domain.prescriptions.round_logic import (
    can_close_round,
    round_workflow_status,
    violation_is_overdue,
)


def test_violation_overdue() -> None:
    today = date(2026, 1, 10)
    assert violation_is_overdue(due_date=date(2026, 1, 9), remediated_at=None, today=today)
    assert not violation_is_overdue(
        due_date=date(2026, 1, 9),
        remediated_at=datetime(2026, 1, 8),
        today=today,
    )


def test_round_workflow_overdue() -> None:
    today = date(2026, 2, 1)
    status = round_workflow_status(
        round_status="open",
        violations=[(date(2026, 1, 15), None)],
        today=today,
    )
    assert status == "overdue"


def test_can_close_round() -> None:
    assert can_close_round([(None, datetime(2026, 1, 1))])
    assert not can_close_round([(None, None)])
