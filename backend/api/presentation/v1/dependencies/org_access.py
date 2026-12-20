"""Проверка принадлежности организации пользователю."""

from __future__ import annotations

import uuid
from dataclasses import dataclass

from fastapi import Depends
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from common.exceptions.errors import ForbiddenError, NotFoundError
from domains.ot.infrastructure.models import OrganizationModel
from domains.users.infrastructure.models import UserModel
from domains.users.infrastructure.auth import current_active_user
from infrastructure.postgres.session import get_session


@dataclass
class OrgAccessContext:
    user_id: uuid.UUID
    organization_id: uuid.UUID


async def require_org_access(
    org_id: uuid.UUID,
    user: UserModel = Depends(current_active_user),
    session: AsyncSession = Depends(get_session),
) -> OrgAccessContext:
    r = await session.execute(
        select(OrganizationModel).where(
            OrganizationModel.id == org_id,
            OrganizationModel.owner_user_id == user.id,
        )
    )
    org = r.scalar_one_or_none()
    if not org:
        raise ForbiddenError("Организация не найдена или недоступна")
    return OrgAccessContext(user_id=user.id, organization_id=org_id)
