"""SQL-реализация репозитория организаций."""

from __future__ import annotations

import uuid

from sqlalchemy import func, select, text
from sqlalchemy.ext.asyncio import AsyncSession

from common.exceptions.errors import ForbiddenError
from domain.organizations.repository import AbstractOrganizationRepository
from domain.organizations.entities import Organization
from domain.organizations.policies import TRIAL_ORG_LIMIT
from domains.ot.infrastructure.models import (
    OrganizationModel,
    SubscriptionModel,
    TariffPlanModel,
    UserActiveOrganizationModel,
)


def _to_entity(model: OrganizationModel) -> Organization:
    return Organization(
        id=model.id,
        owner_user_id=model.owner_user_id,
        name=model.name,
        status=model.status,
        details=dict(model.details or {}),
    )


class SqlOrganizationRepository(AbstractOrganizationRepository):
    def __init__(self, session: AsyncSession) -> None:
        self._session = session
        self._loaded: dict[uuid.UUID, OrganizationModel] = {}

    async def list_by_owner(self, user_id: uuid.UUID) -> list[Organization]:
        result = await self._session.execute(
            select(OrganizationModel).where(OrganizationModel.owner_user_id == user_id)
        )
        return [_to_entity(row) for row in result.scalars().all()]

    async def get_owned(
        self, user_id: uuid.UUID, organization_id: uuid.UUID
    ) -> Organization | None:
        model = (
            await self._session.execute(
                select(OrganizationModel).where(
                    OrganizationModel.id == organization_id,
                    OrganizationModel.owner_user_id == user_id,
                )
            )
        ).scalar_one_or_none()
        if model is None:
            return None
        self._loaded[model.id] = model
        return _to_entity(model)

    async def add(self, user_id: uuid.UUID, name: str) -> Organization:
        model = OrganizationModel(owner_user_id=user_id, name=name)
        self._session.add(model)
        await self._session.flush()
        await self._session.refresh(model)
        self._loaded[model.id] = model
        return _to_entity(model)

    async def save(self, organization: Organization) -> Organization:
        model = self._loaded.get(organization.id)
        if model is None:
            loaded = await self.get_owned(organization.owner_user_id, organization.id)
            if loaded is None:
                raise ForbiddenError("Организация недоступна")
            model = self._loaded[organization.id]
        model.name = organization.name
        model.status = organization.status
        model.details = organization.details
        return _to_entity(model)

    async def refresh(self, organization: Organization) -> Organization:
        model = self._loaded.get(organization.id)
        if model is None:
            return organization
        await self._session.refresh(model)
        self._loaded[model.id] = model
        return _to_entity(model)

    async def lock_owner_for_create(self, user_id: uuid.UUID) -> None:
        """Сериализация параллельных POST /organizations для одного владельца."""
        lock_key = user_id.int % (2**31 - 1)
        await self._session.execute(text("SELECT pg_advisory_xact_lock(:k)"), {"k": lock_key})
        sub = (
            await self._session.execute(
                select(SubscriptionModel)
                .where(SubscriptionModel.user_id == user_id)
                .with_for_update()
            )
        ).scalar_one_or_none()
        if sub is not None:
            return
        await self._session.execute(
            select(OrganizationModel.id)
            .where(OrganizationModel.owner_user_id == user_id)
            .with_for_update()
        )

    async def resolve_org_limit(self, user_id: uuid.UUID) -> int | None:
        sub = (
            await self._session.execute(
                select(SubscriptionModel).where(SubscriptionModel.user_id == user_id)
            )
        ).scalar_one_or_none()
        if not sub:
            return TRIAL_ORG_LIMIT
        plan = (
            await self._session.execute(
                select(TariffPlanModel).where(TariffPlanModel.code == sub.tariff_code)
            )
        ).scalar_one_or_none()
        if plan:
            return plan.org_limit
        if sub.status == "trial":
            return TRIAL_ORG_LIMIT
        return TRIAL_ORG_LIMIT

    async def count_active(self, user_id: uuid.UUID) -> int:
        result = await self._session.execute(
            select(func.count())
            .select_from(OrganizationModel)
            .where(
                OrganizationModel.owner_user_id == user_id,
                OrganizationModel.status == "active",
            )
        )
        return int(result.scalar_one())

    async def get_active_id(self, user_id: uuid.UUID) -> uuid.UUID | None:
        row = (
            await self._session.execute(
                select(UserActiveOrganizationModel).where(
                    UserActiveOrganizationModel.user_id == user_id
                )
            )
        ).scalar_one_or_none()
        if row is None:
            return None
        return row.organization_id

    async def set_active(self, user_id: uuid.UUID, organization_id: uuid.UUID) -> None:
        existing = (
            await self._session.execute(
                select(UserActiveOrganizationModel).where(
                    UserActiveOrganizationModel.user_id == user_id
                )
            )
        ).scalar_one_or_none()
        if existing:
            existing.organization_id = organization_id
            return
        self._session.add(
            UserActiveOrganizationModel(user_id=user_id, organization_id=organization_id)
        )
