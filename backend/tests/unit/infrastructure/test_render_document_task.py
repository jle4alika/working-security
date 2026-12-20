from __future__ import annotations

import uuid
from unittest.mock import MagicMock

import pytest

from domains.ot.infrastructure.persistence.file_access import FileReference
from domains.ot.infrastructure.celery_tasks.document_generation import render_document_task


def test_render_document_task_returns_file_id(monkeypatch) -> None:
    file_id = uuid.uuid4()
    ref = FileReference(
        id=file_id,
        mime_type="application/zip",
        size_bytes=42,
        storage_key="test.zip",
    )
    monkeypatch.setattr(
        "domains.ot.infrastructure.celery_tasks.document_generation.persist_rendered_document_sync",
        lambda **_k: ref,
    )
    monkeypatch.setattr(
        "domains.ot.infrastructure.celery_tasks.document_generation.mark_document_pack_run_ready_sync",
        MagicMock(),
    )

    result = render_document_task.run(
        template_code="document_pack.archive_zip",
        organization_id=str(uuid.uuid4()),
        owner_user_id=str(uuid.uuid4()),
        context={"deliverables": [], "gaps": []},
    )
    assert result["status"] == "done"
    assert result["file_id"] == str(file_id)
    assert result["size_bytes"] == 42


def test_render_document_task_requires_owner() -> None:
    with pytest.raises(ValueError, match="owner_user_id"):
        render_document_task.run(
            template_code="builtin.simple_docx",
            organization_id=str(uuid.uuid4()),
            context={"title": "T", "paragraphs": ["a"]},
        )
