"""Этапы расследования М13."""

from __future__ import annotations

from datetime import datetime, timedelta

CASE_KINDS = frozenset({"dangerous_situation", "microtrauma", "accident"})
SEVERITIES = frozenset({"low", "medium", "high", "fatal"})
WORKFLOW_STATUSES = frozenset({"registered", "investigation", "act_preparation", "closed"})

_TRANSITIONS: dict[str, frozenset[str]] = {
    "registered": frozenset({"investigation"}),
    "investigation": frozenset({"act_preparation", "closed"}),
    "act_preparation": frozenset({"closed"}),
    "closed": frozenset(),
}

DEFAULT_STAGE_TEMPLATES: dict[str, list[tuple[str, str, bool]]] = {
    "dangerous_situation": [
        ("urgent_actions", "Срочные меры", True),
        ("root_cause", "Анализ причин", False),
        ("preventive", "Профилактика", False),
    ],
    "microtrauma": [
        ("urgent_actions", "Первая помощь и фиксация", True),
        ("journal", "Запись в журнале микротравм", False),
    ],
    "accident": [
        ("urgent_actions", "Срочные действия", True),
        ("commission", "Комиссия и опрос", False),
        ("act_n1", "Формирование акта Н-1", False),
        ("investigation_report", "Отчёт о расследовании", False),
    ],
}


def can_transition(current: str, target: str) -> bool:
    return target in _TRANSITIONS.get(current, frozenset())


def investigation_deadline(incident_date: datetime | None, *, extensions: int) -> datetime | None:
    if incident_date is None:
        return None
    base_days = 15 if extensions == 0 else 15 + extensions * 5
    return incident_date + timedelta(days=base_days)


def days_without_accident(
    incidents: list[tuple[str, datetime | None]], *, today: datetime
) -> int | None:
    accidents = [d for kind, d in incidents if kind == "accident" and d is not None and d <= today]
    if not accidents:
        return None
    last = max(accidents)
    return (today.date() - last.date()).days
