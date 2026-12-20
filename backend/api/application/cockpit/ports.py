"""Порт хранения публичной ссылки и снимка пульта."""

from __future__ import annotations

from abc import ABC, abstractmethod
from datetime import datetime
from typing import Any
from uuid import UUID

from application.cockpit.dto import CockpitShareOrganization, CockpitShareRecord


class AbstractCockpitSharePort(ABC):
    @abstractmethod
    async def save_token(
        self,
        *,
        token: str,
        resource_type: str,
        resource_id: UUID,
        expires_at: datetime,
    ) -> None: ...

    @abstractmethod
    async def get_token(self, token: str) -> CockpitShareRecord | None: ...

    @abstractmethod
    async def get_organization(self, organization_id: UUID) -> CockpitShareOrganization | None: ...

    @abstractmethod
    async def load_radar(self, *, user_id: UUID, organization_id: UUID) -> dict[str, Any]: ...

    @abstractmethod
    async def load_feed(self, *, user_id: UUID, organization_id: UUID) -> dict[str, Any]: ...

    @abstractmethod
    async def commit(self) -> None: ...
