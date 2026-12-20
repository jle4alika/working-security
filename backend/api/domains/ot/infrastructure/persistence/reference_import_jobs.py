"""Job admin-импорта справочников и поиск редакции."""

from __future__ import annotations

from typing import Any
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from domains.ot.infrastructure.models import ReferenceEditionModel, ReferenceImportJobModel


class SqlAlchemyEditionLookup:
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def find_id(self, code: str, version: str) -> UUID | None:
        result = await self._session.execute(
            select(ReferenceEditionModel).where(
                ReferenceEditionModel.code == code,
                ReferenceEditionModel.version == version,
            )
        )
        row = result.scalar_one_or_none()
        return row.id if row else None


class SqlAlchemyReferenceImportJobs:
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def create(
        self,
        *,
        actor_user_id: UUID,
        kind: str,
        edition_id: UUID | None,
        status: str,
        errors: list[dict[str, Any]],
        stats: dict[str, Any],
        payload: dict[str, Any],
    ) -> ReferenceImportJobModel:
        row = ReferenceImportJobModel(
            actor_user_id=actor_user_id,
            kind=kind,
            edition_id=edition_id,
            status=status,
            errors=errors,
            stats=stats,
            payload=payload,
        )
        self._session.add(row)
        await self._session.flush()
        await self._session.commit()
        await self._session.refresh(row)
        return row

    async def get(self, job_id: UUID) -> ReferenceImportJobModel | None:
        result = await self._session.execute(
            select(ReferenceImportJobModel).where(ReferenceImportJobModel.id == job_id)
        )
        return result.scalar_one_or_none()
