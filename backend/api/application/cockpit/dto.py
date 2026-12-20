"""DTO сценариев пульта М15."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from uuid import UUID


@dataclass(frozen=True)
class CockpitShareRecord:
    token: str
    resource_type: str
    resource_id: UUID
    expires_at: datetime | None


@dataclass(frozen=True)
class CockpitShareOrganization:
    id: UUID
    owner_user_id: UUID
    name: str


@dataclass(frozen=True)
class CockpitShareCreated:
    public_url: str
    expires_at: str
