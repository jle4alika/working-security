"""Use-case организаций: список, карточка, создание с лимитом, активная org."""

from __future__ import annotations

from typing import Any
from uuid import UUID

from common.exceptions.errors import AppError, ForbiddenError
from application.organizations.dto import OrganizationCardDTO
from application.organizations.ports import (
    AbstractOrganizationService,
    AbstractOrganizationUnitOfWork,
)
from domain.organizations.repository import AbstractOrganizationRepository
from application.organizations.requisites import merge_organization_details
from domain.organizations.entities import Organization
from domain.organizations.policies import ensure_within_org_limit


async def guard_new_organization(
    organizations: AbstractOrganizationRepository,
    user_id: UUID,
) -> None:
    """Блокировка владельца, предел тарифа, число активных org."""
    await organizations.lock_owner_for_create(user_id)
    limit = await organizations.resolve_org_limit(user_id)
    active_count = await organizations.count_active(user_id)
    ensure_within_org_limit(active_count=active_count, limit=limit)


def _card(organization: Organization) -> OrganizationCardDTO:
    return OrganizationCardDTO(
        id=organization.id,
        name=organization.name,
        status=organization.status,
        details=organization.details or {},
    )


class OrganizationService(AbstractOrganizationService):
    def __init__(self, uow: AbstractOrganizationUnitOfWork) -> None:
        self._uow = uow

    async def list_organizations(self, user_id: UUID) -> list[OrganizationCardDTO]:
        rows = await self._uow.organizations.list_by_owner(user_id)
        return [_card(row) for row in rows]

    async def get_organization(self, user_id: UUID, organization_id: UUID) -> OrganizationCardDTO:
        organization = await self._require(user_id, organization_id)
        return _card(organization)

    async def update_organization(
        self,
        user_id: UUID,
        organization_id: UUID,
        *,
        name: str | None,
        status: str | None,
        details_patch: dict[str, Any] | None,
    ) -> OrganizationCardDTO:
        organization = await self._require(user_id, organization_id)
        if name is not None:
            organization.rename(name)
        if status is not None:
            organization.change_status(status)
        if details_patch is not None:
            try:
                merged = merge_organization_details(organization.details, details_patch)
            except ValueError as exc:
                raise AppError(str(exc)) from exc
            organization.replace_details(merged)
        saved = await self._uow.organizations.save(organization)
        await self._uow.commit()
        refreshed = await self._uow.organizations.refresh(saved)
        return _card(refreshed)

    async def create_organization(self, user_id: UUID, name: str) -> OrganizationCardDTO:
        await guard_new_organization(self._uow.organizations, user_id)
        created = await self._uow.organizations.add(user_id, name)
        await self._uow.commit()
        return _card(created)

    async def set_active(self, user_id: UUID, organization_id: UUID) -> UUID:
        await self._require(user_id, organization_id)
        await self._uow.organizations.set_active(user_id, organization_id)
        await self._uow.commit()
        return organization_id

    async def get_active(self, user_id: UUID) -> UUID | None:
        return await self._uow.organizations.get_active_id(user_id)

    async def _require(self, user_id: UUID, organization_id: UUID) -> Organization:
        organization = await self._uow.organizations.get_owned(user_id, organization_id)
        if organization is None:
            raise ForbiddenError("Организация недоступна")
        return organization
