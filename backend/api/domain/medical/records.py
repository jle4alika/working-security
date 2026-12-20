"""Записи кампании медосмотра М08 без ORM."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any
from uuid import UUID


@dataclass
class MedicalCampaignRecord:
    id: UUID
    title: str
    status: str
    campaign_year: int | None
    campaign_kind: str | None
    workflow_status: str
    payload: dict[str, Any] = field(default_factory=dict)


@dataclass
class EmployeePreviewRecord:
    id: UUID
    full_name: str
    position_title: str
