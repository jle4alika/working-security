"""Доменные события (dataclass) для шины §8."""

from __future__ import annotations

from dataclasses import asdict, dataclass
from datetime import date
from typing import Any
from uuid import UUID


@dataclass(frozen=True, slots=True)
class IncidentCreatedEvent:
    organization_id: UUID
    case_id: UUID
    owner_user_id: UUID
    case_kind: str
    severity: str
    incident_date: date | None

    def to_payload(self) -> dict[str, Any]:
        data = asdict(self)
        data["organization_id"] = str(self.organization_id)
        data["case_id"] = str(self.case_id)
        data["owner_user_id"] = str(self.owner_user_id)
        if self.incident_date:
            data["incident_date"] = self.incident_date.isoformat()
        else:
            data["incident_date"] = None
        return data


@dataclass(frozen=True, slots=True)
class WorkPermitIssuedEvent:
    organization_id: UUID
    permit_id: UUID
    owner_user_id: UUID
    valid_from: date | None
    valid_until: date | None

    def to_payload(self) -> dict[str, Any]:
        return {
            "organization_id": str(self.organization_id),
            "permit_id": str(self.permit_id),
            "owner_user_id": str(self.owner_user_id),
            "valid_from": self.valid_from.isoformat() if self.valid_from else None,
            "valid_until": self.valid_until.isoformat() if self.valid_until else None,
        }
