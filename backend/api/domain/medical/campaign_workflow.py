"""Статусы кампании медосмотра М08."""

from __future__ import annotations

WORKFLOW_STATUSES = frozenset({"draft", "active", "closed"})

_TRANSITIONS: dict[str, frozenset[str]] = {
    "draft": frozenset({"active"}),
    "active": frozenset({"closed"}),
    "closed": frozenset(),
}


def can_transition(current: str, target: str) -> bool:
    return target in _TRANSITIONS.get(current, frozenset())
