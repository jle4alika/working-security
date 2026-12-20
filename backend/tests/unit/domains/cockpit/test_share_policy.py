"""Публичный снимок пульта: TTL и белый список полей."""

from __future__ import annotations

from datetime import datetime, timedelta

from domain.cockpit.share_policy import (
    public_cockpit_snapshot,
    share_expires_at,
    share_token_is_active,
)


def test_share_expires_at_uses_ttl_days() -> None:
    now = datetime(2026, 12, 20, 12, 0, 0)
    expires = share_expires_at(now=now, ttl_days=7)
    assert expires == now + timedelta(days=7)


def test_expired_share_token_inactive() -> None:
    now = datetime(2026, 12, 20, 12, 0, 0)
    assert not share_token_is_active(expires_at=now - timedelta(hours=1), now=now)


def test_public_snapshot_strips_pii_and_titles() -> None:
    snapshot = public_cockpit_snapshot(
        organization_id="org-1",
        organization_name="Завод",
        expires_at=datetime(2026, 12, 27, 12, 0, 0),
        radar={
            "global_index": 70,
            "weights_note": "equal_weights_no_config_rules",
            "directions": {
                "training": {
                    "value": 70,
                    "status": "warning",
                    "weight": 1,
                    "metrics": {"blocked_employee_count": 3, "overdue_count": 1},
                }
            },
            "problems": [{"kind": "training_overdue", "count": 1, "severity": "medium"}],
            "expense_forecast": {"status": "no_data"},
        },
        feed={
            "days": 90,
            "events": [
                {
                    "id": "evt-1",
                    "occurred_at": "2026-12-01T00:00:00+00:00",
                    "kind": "incident",
                    "title": "Травма Иванова И.И.",
                    "organization_id": "org-1",
                    "employee_id": "emp-1",
                }
            ],
        },
    )
    assert snapshot["organization_name"] == "Завод"
    assert "metrics" not in snapshot["radar"]["directions"]["training"]
    assert "expense_forecast" not in snapshot["radar"]
    event = snapshot["feed"]["events"][0]
    assert event == {"occurred_at": "2026-12-01T00:00:00+00:00", "kind": "incident"}
    assert "title" not in event
    assert "employee_id" not in event
    assert "id" not in event
