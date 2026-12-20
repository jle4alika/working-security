"""Сборка сценария публичной ссылки пульта."""

from __future__ import annotations

from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from application.cockpit.share import CockpitShareService
from domains.ot.infrastructure.persistence.cockpit_public_share import SqlAlchemyCockpitShareAdapter
from infrastructure.postgres.session import get_session


def get_cockpit_share_service(
    session: AsyncSession = Depends(get_session),
) -> CockpitShareService:
    return CockpitShareService(SqlAlchemyCockpitShareAdapter(session))
