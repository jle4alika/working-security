"""Сборка UoW и сервиса организаций (composition root ручек)."""

from __future__ import annotations

from collections.abc import AsyncGenerator
from typing import Annotated

from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from application.organizations.ports import (
    AbstractOrganizationService,
    AbstractOrganizationUnitOfWork,
)
from application.organizations.service import OrganizationService
from domains.ot.infrastructure.persistence.organization_uow import OrganizationUnitOfWork
from infrastructure.postgres.session import get_session

__all__ = ["get_organization_service", "OrganizationServiceDep"]


async def get_organization_uow(
    session: AsyncSession = Depends(get_session),
) -> AsyncGenerator[AbstractOrganizationUnitOfWork, None]:
    async with OrganizationUnitOfWork(session) as uow:
        yield uow


async def get_organization_service(
    uow: Annotated[AbstractOrganizationUnitOfWork, Depends(get_organization_uow)],
) -> AbstractOrganizationService:
    return OrganizationService(uow)


OrganizationServiceDep = Annotated[AbstractOrganizationService, Depends(get_organization_service)]
