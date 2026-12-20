"""Статусы пункта плана М16."""

from __future__ import annotations

ITEM_STATUSES = frozenset({"planned", "in_progress", "done", "cancelled"})
SOURCE_TYPES = frozenset(
    {"manual", "audit", "prescription", "risk", "sout", "incident", "sfr", "forecast"}
)

_TRANSITIONS: dict[str, frozenset[str]] = {
    "planned": frozenset({"in_progress", "cancelled"}),
    "in_progress": frozenset({"done", "cancelled", "planned"}),
    "done": frozenset(),
    "cancelled": frozenset({"planned"}),
}


def can_transition_item(current: str, target: str) -> bool:
    return target in _TRANSITIONS.get(current, frozenset())
