"""Доступ к админ-ручкам: суперпользователь или оператор (только чтение)."""

from __future__ import annotations

from fastapi import Depends
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from common.exceptions.errors import ForbiddenError
from domains.ot.infrastructure.models import UserProfileModel
from domains.users.infrastructure.auth import current_active_user
from domains.users.infrastructure.models import UserModel
from infrastructure.postgres.session import get_session


async def require_admin(user: UserModel = Depends(current_active_user)) -> UserModel:
    if not user.is_superuser:
        raise ForbiddenError("Только администратор")
    return user


async def require_admin_read(
    user: UserModel = Depends(current_active_user),
    session: AsyncSession = Depends(get_session),
) -> UserModel:
    if user.is_superuser:
        return user
    r = await session.execute(select(UserProfileModel).where(UserProfileModel.user_id == user.id))
    profile = r.scalar_one_or_none()
    if profile and profile.is_operator:
        return user
    raise ForbiddenError("Нет доступа к админке")
