"""Порты admin-импорта справочников: редакция и job без SQL в сценарии."""

from __future__ import annotations

from typing import Any, Protocol
from uuid import UUID


class AbstractEditionLookup(Protocol):
    async def find_id(self, code: str, version: str) -> UUID | None: ...


class AbstractReferenceImportJobs(Protocol):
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
    ) -> Any: ...

    async def get(self, job_id: UUID) -> Any | None: ...
