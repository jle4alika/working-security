"""Записи выдачи СИЗ без ORM."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date
from typing import Any
from uuid import UUID


@dataclass
class PpeIssueRecord:
    id: UUID
    title: str
    status: str
    employee_id: UUID | None
    etn_profession_code: str
    ppe_norm_code: str
    issue_date: date | None
    wear_days: int
    size_label: str
    source_risk_card_id: UUID | None
    replacement_due_date: date | None
    payload: dict[str, Any] = field(default_factory=dict)


@dataclass
class EmployeeNameRecord:
    id: UUID
    full_name: str


@dataclass
class RiskCardRecord:
    id: UUID
    hazard_code: str
    control_measures: list[Any]
    position_title: str
    payload: dict[str, Any] = field(default_factory=dict)
