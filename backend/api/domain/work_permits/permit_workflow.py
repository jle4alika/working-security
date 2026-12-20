"""State machine наряда-допуска М14."""

from __future__ import annotations

TEMPLATE_KINDS = frozenset({"height", "fire", "ozp", "electrical", "general"})
WORKFLOW_STATUSES = frozenset({"draft", "issued", "daily", "extended", "closed", "void"})

_TRANSITIONS: dict[str, frozenset[str]] = {
    "draft": frozenset({"issued", "void"}),
    "issued": frozenset({"daily", "extended", "closed", "void"}),
    "daily": frozenset({"extended", "closed", "void"}),
    "extended": frozenset({"daily", "closed", "void"}),
    "closed": frozenset(),
    "void": frozenset(),
}


def can_transition(current: str, target: str) -> bool:
    return target in _TRANSITIONS.get(current, frozenset())
