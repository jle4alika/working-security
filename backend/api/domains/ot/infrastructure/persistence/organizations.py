"""Фасад прежних вызовов лимита и создания организации.

Сценарий — `application.organizations`, SQL — `organization_repository`.
"""

from __future__ import annotations

import uuid

from sqlalchemy.ext.asyncio import AsyncSession

from application.organizations.service import OrganizationService, guard_new_organization
from domain.organizations.policies import TRIAL_ORG_LIMIT
from domains.ot.infrastructure.persistence.organization_repository import SqlOrganizationRepository
from domains.ot.infrastructure.persistence.organization_uow import OrganizationUnitOfWork

__all__ = ["TRIAL_ORG_LIMIT", "OrganizationPolicy", "create_organization"]


class OrganizationPolicy:
    """Фасад над репозиторием. Лимит проверяет domain через OrganizationService."""

    def __init__(self, session: AsyncSession) -> None:
        self._repo = SqlOrganizationRepository(session)

    async def active_org_count(self, user_id: uuid.UUID) -> int:
        return await self._repo.count_active(user_id)

    async def resolve_org_limit(self, user_id: uuid.UUID) -> int | None:
        return await self._repo.resolve_org_limit(user_id)

    async def ensure_can_create(self, user_id: uuid.UUID) -> None:
        await guard_new_organization(self._repo, user_id)


async def create_organization(
    session: AsyncSession,
    *,
    user_id: uuid.UUID,
    name: str,
):
    service = OrganizationService(OrganizationUnitOfWork(session))
    return await service.create_organization(user_id, name)
