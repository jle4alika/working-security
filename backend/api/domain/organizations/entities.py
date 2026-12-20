"""Организация как сущность кабинета (без ORM)."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any
from uuid import UUID

from common.exceptions.errors import AppError

_STATUSES = frozenset({"active", "archived"})


@dataclass(slots=True, kw_only=True)
class Organization:
    id: UUID
    owner_user_id: UUID
    name: str
    status: str = "active"
    details: dict[str, Any] = field(default_factory=dict)

    def rename(self, name: str) -> None:
        self.name = name

    def change_status(self, status: str) -> None:
        if status not in _STATUSES:
            raise AppError("Недопустимый статус организации")
        self.status = status

    def replace_details(self, details: dict[str, Any]) -> None:
        self.details = details
