from __future__ import annotations

from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from domains.ot.infrastructure.persistence.module_access import ModuleAccessService
from domains.users.infrastructure.models import UserModel
from domains.users.infrastructure.auth import current_active_user
from infrastructure.postgres.session import get_session


def require_module(module_code: str):
    async def _dep(
        user: UserModel = Depends(current_active_user),
        session: AsyncSession = Depends(get_session),
    ) -> None:
        await ModuleAccessService(session).ensure_module(user.id, module_code)

    return _dep
