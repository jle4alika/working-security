"""Правила программ обучения М06 (ТЗ §7 М06)."""

from __future__ import annotations

# program_type -> (min_hours, min_practice_percent)
_TYPE_REQUIREMENTS: dict[str, tuple[int, int]] = {
    "b": (16, 25),
    "first_aid": (8, 50),
}

WORKFLOW_STATUSES = frozenset({"draft", "approved", "archived"})


def approval_blockers(
    *,
    program_type: str,
    total_hours: int,
    practice_percent: int,
) -> list[str]:
    """Сообщения, мешающие утвердить программу."""
    key = program_type.strip().lower()
    if key == "б":
        key = "b"
    req = _TYPE_REQUIREMENTS.get(key)
    if not req:
        return []
    min_h, min_pct = req
    blockers: list[str] = []
    if total_hours < min_h:
        blockers.append(f"Минимум {min_h} ч для типа {program_type}")
    if practice_percent < min_pct:
        blockers.append(f"Минимум {min_pct}% практики для типа {program_type}")
    return blockers
