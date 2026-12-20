from __future__ import annotations

import uuid
from unittest.mock import AsyncMock, MagicMock

import pytest

from common.exceptions.errors import ForbiddenError
from domains.ot.infrastructure.persistence.file_access import FileAccessService
from domains.ot.infrastructure.models import FileObjectModel
from infrastructure.files.local_storage import LocalFileStorage


@pytest.mark.asyncio
async def test_save_rendered_document_creates_file_record(tmp_path) -> None:
    storage = LocalFileStorage(base_path=str(tmp_path))
    service = FileAccessService(storage=storage)
    org_id = uuid.uuid4()
    owner_id = uuid.uuid4()
    added: list[FileObjectModel] = []

    session = AsyncMock()
    session.add = MagicMock(side_effect=lambda row: added.append(row))
    session.flush = AsyncMock()

    ref = await service.save_rendered_document(
        session,
        template_code="audit.report_word",
        owner_user_id=owner_id,
        organization_id=org_id,
        context={"title": "Отчёт", "paragraphs": ["пункт 1"]},
    )

    assert len(added) == 1
    row = added[0]
    assert row.organization_id == org_id
    assert row.owner_user_id == owner_id
    assert row.size_bytes == ref.size_bytes
    assert ref.mime_type.endswith("wordprocessingml.document")
    assert storage.read_bytes(ref.storage_key)[:2] == b"PK"
    session.flush.assert_awaited_once()


@pytest.mark.asyncio
async def test_file_access_forbidden_when_owner_mismatch() -> None:
    org_id = uuid.uuid4()
    owner_id = uuid.uuid4()
    other_owner = uuid.uuid4()
    file_id = uuid.uuid4()

    row = FileObjectModel(
        id=file_id,
        organization_id=org_id,
        owner_user_id=owner_id,
        storage_key="missing.bin",
        mime_type="application/octet-stream",
        size_bytes=0,
    )

    session = AsyncMock()
    result = MagicMock()
    result.scalar_one_or_none.return_value = row
    session.execute = AsyncMock(return_value=result)

    service = FileAccessService(storage=MagicMock())
    with pytest.raises(ForbiddenError):
        await service.get_for_download(
            session,
            file_id=file_id,
            organization_id=org_id,
            owner_user_id=other_owner,
        )
