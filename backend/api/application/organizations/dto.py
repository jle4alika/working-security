"""Ответы use-case организаций. Поля совпадают с JSON ручек `/organizations`."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any
from uuid import UUID


@dataclass(frozen=True, slots=True)
class OrganizationCardDTO:
    id: UUID
    name: str
    status: str
    details: dict[str, Any]
