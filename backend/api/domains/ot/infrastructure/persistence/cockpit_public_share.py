"""SQL-адаптер публичной ссылки пульта М15."""

from __future__ import annotations

from datetime import datetime
from typing import Any
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from application.cockpit.dto import CockpitShareOrganization, CockpitShareRecord
from application.cockpit.ports import AbstractCockpitSharePort
from domains.ot.infrastructure.models import OrganizationModel, PublicShareTokenModel
from domains.ot.infrastructure.persistence.cockpit_read_model import (
    materialize_feed,
    materialize_org_radar,
)


class SqlAlchemyCockpitShareAdapter(AbstractCockpitSharePort):
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def save_token(
        self,
        *,
        token: str,
        resource_type: str,
        resource_id: UUID,
        expires_at: datetime,
    ) -> None:
        self._session.add(
            PublicShareTokenModel(
                token=token,
                resource_type=resource_type,
                resource_id=resource_id,
                expires_at=expires_at,
            )
        )

    async def get_token(self, token: str) -> CockpitShareRecord | None:
        result = await self._session.execute(
            select(PublicShareTokenModel).where(PublicShareTokenModel.token == token)
        )
        row = result.scalar_one_or_none()
        if row is None:
            return None
        return CockpitShareRecord(
            token=row.token,
            resource_type=row.resource_type,
            resource_id=row.resource_id,
            expires_at=row.expires_at,
        )

    async def get_organization(self, organization_id: UUID) -> CockpitShareOrganization | None:
        result = await self._session.execute(
            select(OrganizationModel).where(OrganizationModel.id == organization_id)
        )
        row = result.scalar_one_or_none()
        if row is None:
            return None
        return CockpitShareOrganization(
            id=row.id,
            owner_user_id=row.owner_user_id,
            name=row.name,
        )

    async def load_radar(self, *, user_id: UUID, organization_id: UUID) -> dict[str, Any]:
        return await materialize_org_radar(self._session, user_id, organization_id)

    async def load_feed(self, *, user_id: UUID, organization_id: UUID) -> dict[str, Any]:
        return await materialize_feed(self._session, user_id, org_id=organization_id)

    async def commit(self) -> None:
        await self._session.commit()
