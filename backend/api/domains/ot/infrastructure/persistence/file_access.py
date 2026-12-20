"""Сохранение и выдача файлов с проверкой org/владельца."""

from __future__ import annotations

import uuid
from dataclasses import dataclass
from typing import Any

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from common.exceptions.errors import ForbiddenError, NotFoundError
from domains.ot.infrastructure.models import FileObjectModel
from infrastructure.document_generation.registry import render_document_with_metadata
from infrastructure.files.local_storage import LocalFileStorage


@dataclass(frozen=True)
class FileReference:
    id: uuid.UUID
    mime_type: str
    size_bytes: int
    storage_key: str


@dataclass(frozen=True)
class FileDownload:
    reference: FileReference
    data: bytes


class FileAccessService:
    def __init__(self, storage: LocalFileStorage | None = None) -> None:
        self._storage = storage or LocalFileStorage()

    async def save_rendered_document(
        self,
        session: AsyncSession,
        *,
        template_code: str,
        owner_user_id: uuid.UUID,
        organization_id: uuid.UUID | None,
        context: dict[str, Any] | None = None,
        edition_id: str | None = None,
    ) -> FileReference:
        rendered = render_document_with_metadata(
            template_code,
            edition_id=edition_id,
            organization_id=str(organization_id) if organization_id else None,
            context=context,
        )
        return await self.save_bytes(
            session,
            data=rendered.data,
            mime_type=rendered.mime_type,
            owner_user_id=owner_user_id,
            organization_id=organization_id,
            suffix=rendered.file_suffix,
        )

    async def save_bytes(
        self,
        session: AsyncSession,
        *,
        data: bytes,
        mime_type: str,
        owner_user_id: uuid.UUID,
        organization_id: uuid.UUID | None,
        suffix: str = ".bin",
    ) -> FileReference:
        storage_key = self._storage.save_bytes(data, suffix=suffix)
        row = FileObjectModel(
            organization_id=organization_id,
            owner_user_id=owner_user_id,
            storage_key=storage_key,
            mime_type=mime_type,
            size_bytes=len(data),
        )
        session.add(row)
        await session.flush()
        return FileReference(
            id=row.id,
            mime_type=mime_type,
            size_bytes=len(data),
            storage_key=storage_key,
        )

    async def get_for_download(
        self,
        session: AsyncSession,
        *,
        file_id: uuid.UUID,
        organization_id: uuid.UUID,
        owner_user_id: uuid.UUID,
    ) -> FileDownload:
        """Выдача владельцу по org; статус подписки (expired) на скачивание не влияет (ТЗ `30`)."""
        r = await session.execute(select(FileObjectModel).where(FileObjectModel.id == file_id))
        row = r.scalar_one_or_none()
        if not row:
            raise NotFoundError("Файл не найден")
        if row.organization_id != organization_id:
            raise ForbiddenError("Файл недоступен для организации")
        if row.owner_user_id != owner_user_id:
            raise ForbiddenError("Файл недоступен")
        data = self._storage.read_bytes(row.storage_key)
        ref = FileReference(
            id=row.id,
            mime_type=row.mime_type,
            size_bytes=row.size_bytes,
            storage_key=row.storage_key,
        )
        return FileDownload(reference=ref, data=data)

    async def get_owned_cockpit_file(
        self,
        session: AsyncSession,
        *,
        file_id: uuid.UUID,
        owner_user_id: uuid.UUID,
    ) -> FileDownload:
        """Файл пульта без org: только владелец и organization_id IS NULL."""
        r = await session.execute(select(FileObjectModel).where(FileObjectModel.id == file_id))
        row = r.scalar_one_or_none()
        if not row:
            raise NotFoundError("Файл не найден")
        if row.owner_user_id != owner_user_id or row.organization_id is not None:
            raise ForbiddenError("Файл недоступен")
        data = self._storage.read_bytes(row.storage_key)
        ref = FileReference(
            id=row.id,
            mime_type=row.mime_type,
            size_bytes=row.size_bytes,
            storage_key=row.storage_key,
        )
        return FileDownload(reference=ref, data=data)
