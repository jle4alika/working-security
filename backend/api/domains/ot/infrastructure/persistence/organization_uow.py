"""Unit of Work организаций."""

from __future__ import annotations

from sqlalchemy.ext.asyncio import AsyncSession

from application.organizations.ports import AbstractOrganizationUnitOfWork
from domains.ot.infrastructure.persistence.organization_repository import SqlOrganizationRepository
from infrastructure.persistence.uow.base_sqlalchemy_uow import BaseUnitOfWork


class OrganizationUnitOfWork(BaseUnitOfWork, AbstractOrganizationUnitOfWork):
    organizations: SqlOrganizationRepository

    def __init__(self, session: AsyncSession) -> None:
        super().__init__(session)
        self.organizations = SqlOrganizationRepository(session)

    def _uow_marker(self) -> None:
        return None
