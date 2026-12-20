"""Порты сценариев организаций: сервис и единица работы."""

from __future__ import annotations

from abc import ABC, abstractmethod
from types import TracebackType
from typing import Any, Self
from uuid import UUID

from application.organizations.dto import OrganizationCardDTO
from domain.organizations.repository import AbstractOrganizationRepository


class AbstractOrganizationUnitOfWork(ABC):
    organizations: AbstractOrganizationRepository

    @abstractmethod
    async def __aenter__(self) -> Self: ...

    @abstractmethod
    async def __aexit__(
        self,
        exc_type: type[BaseException] | None,
        exc_val: BaseException | None,
        exc_tb: TracebackType | None,
    ) -> None: ...

    @abstractmethod
    async def commit(self) -> None: ...

    @abstractmethod
    async def rollback(self) -> None: ...


class AbstractOrganizationService(ABC):
    @abstractmethod
    async def list_organizations(self, user_id: UUID) -> list[OrganizationCardDTO]: ...

    @abstractmethod
    async def get_organization(
        self, user_id: UUID, organization_id: UUID
    ) -> OrganizationCardDTO: ...

    @abstractmethod
    async def update_organization(
        self,
        user_id: UUID,
        organization_id: UUID,
        *,
        name: str | None,
        status: str | None,
        details_patch: dict[str, Any] | None,
    ) -> OrganizationCardDTO: ...

    @abstractmethod
    async def create_organization(self, user_id: UUID, name: str) -> OrganizationCardDTO: ...

    @abstractmethod
    async def set_active(self, user_id: UUID, organization_id: UUID) -> UUID: ...

    @abstractmethod
    async def get_active(self, user_id: UUID) -> UUID | None: ...
