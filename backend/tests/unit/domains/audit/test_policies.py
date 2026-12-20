from __future__ import annotations

from datetime import datetime

from domain.audit.policies import SyncConflictPolicy


def test_last_write_wins_incoming_newer() -> None:
    policy = SyncConflictPolicy()
    assert policy.should_apply_incoming(
        incoming={"updated_at": "2026-01-02T00:00:00Z"},
        server_updated_at=datetime(2026, 1, 1),
    )


def test_last_write_wins_server_newer_skips() -> None:
    policy = SyncConflictPolicy()
    assert not policy.should_apply_incoming(
        incoming={"updated_at": "2026-01-01T00:00:00Z"},
        server_updated_at=datetime(2026, 1, 2),
    )


def test_missing_incoming_timestamp_server_kept() -> None:
    policy = SyncConflictPolicy()
    assert not policy.should_apply_incoming(incoming={}, server_updated_at=datetime(2026, 1, 2))


def test_missing_both_timestamps_accepts_incoming() -> None:
    policy = SyncConflictPolicy()
    assert policy.should_apply_incoming(incoming={}, server_updated_at=None)


def test_server_wins_mode_rejects_when_server_row_exists() -> None:
    policy = SyncConflictPolicy(SyncConflictPolicy.SERVER_WINS)
    assert not policy.should_apply_incoming(
        incoming={"updated_at": "2026-06-01T00:00:00Z"},
        server_updated_at=datetime(2026, 1, 1),
    )
