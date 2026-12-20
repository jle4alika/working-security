"""Записи карты риска М10 без ORM."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any
from uuid import UUID


@dataclass
class RiskCardRecord:
    id: UUID
    title: str
    status: str
    position_title: str
    hazard_code: str
    severity: int
    probability: int
    residual_severity: int | None
    residual_probability: int | None
    control_measures: list | None
    payload: dict[str, Any] = field(default_factory=dict)
