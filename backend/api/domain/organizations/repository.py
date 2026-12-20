"""Порт репозитория организаций. Реализация — в infrastructure."""

from __future__ import annotations

from abc import ABC, abstractmethod
from uuid import UUID

from domain.organizations.entities import Organization


class AbstractOrganizationRepository(ABC):
    @abstractmethod
    async def list_by_owner(self, user_id: UUID) -> list[Organization]: ...

    @abstractmethod
    async def get_owned(self, user_id: UUID, organization_id: UUID) -> Organization | None: ...

    @abstractmethod
    async def add(self, user_id: UUID, name: str) -> Organization: ...

    @abstractmethod
    async def save(self, organization: Organization) -> Organization: ...

    @abstractmethod
    async def refresh(self, organization: Organization) -> Organization: ...

    @abstractmethod
    async def lock_owner_for_create(self, user_id: UUID) -> None: ...

    @abstractmethod
    async def resolve_org_limit(self, user_id: UUID) -> int | None: ...

    @abstractmethod
    async def count_active(self, user_id: UUID) -> int: ...

    @abstractmethod
    async def get_active_id(self, user_id: UUID) -> UUID | None: ...

    @abstractmethod
    async def set_active(self, user_id: UUID, organization_id: UUID) -> None: ...
