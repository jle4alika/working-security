"""Записи прививок без ORM: то, что видит сценарий."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date
from typing import Any
from uuid import UUID


@dataclass
class VaccinationEventRecord:
    id: UUID
    title: str
    status: str
    employee_id: UUID | None
    vaccine_code: str
    event_date: date | None
    record_status: str
    next_due_date: date | None
    dose_number: int | None
    schedule_year: int | None
    payload: dict[str, Any] = field(default_factory=dict)


@dataclass
class EmployeeNameRecord:
    id: UUID
    full_name: str
