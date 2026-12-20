"""Пульт: направления и просрочки read-model."""

from __future__ import annotations

from datetime import date

from domains.ot.infrastructure.persistence.cockpit_read_model import (
    _direction_entry,
    _parse_payload_due,
    _weighted_org_index,
)


def test_direction_entry_no_data_has_no_value() -> None:
    entry = _direction_entry(value=None, empty_reason="no_training_sessions")
    assert entry["value"] is None
    assert entry["status"] == "no_data"
    assert entry["empty_reason"] == "no_training_sessions"


def test_direction_entry_score_bands() -> None:
    assert _direction_entry(value=85)["status"] == "ok"
    assert _direction_entry(value=70)["status"] == "warning"
    assert _direction_entry(value=40)["status"] == "attention"


def test_weighted_org_index_ignores_no_data() -> None:
    directions = {
        "a": _direction_entry(value=80),
        "b": _direction_entry(value=None, empty_reason="x"),
    }
    assert _weighted_org_index(directions) == 80


def test_parse_payload_due_reads_iso_strings() -> None:
    assert _parse_payload_due({"next_due_date": "2026-01-15"}) == date(2026, 1, 15)
    assert _parse_payload_due({"payload_only": True}) is None
