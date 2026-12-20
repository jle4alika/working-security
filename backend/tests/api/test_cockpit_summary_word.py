"""API: краткая Word-сводка пульта М15."""

from __future__ import annotations

from unittest.mock import AsyncMock, patch
from uuid import uuid4

import pytest
from fastapi import FastAPI
from httpx import AsyncClient

from domains.ot.infrastructure.persistence.module_access import ModuleAccessService
from infrastructure.postgres.session import get_session


class _FileRef:
    def __init__(self, file_id) -> None:
        self.id = file_id
        self.size_bytes = 180
        self.mime_type = "application/vnd.openxmlformats-officedocument.wordprocessingml.document"


@pytest.mark.asyncio
async def test_cockpit_summary_word_returns_file(
    client: AsyncClient, app: FastAPI, sample_user_model, monkeypatch
) -> None:
    file_id = uuid4()
    session = AsyncMock()
    session.commit = AsyncMock()

    async def _summary(_session, _user_id):
        return {
            "global_index": None,
            "directions": {"audit": {"value": None, "status": "no_data"}},
            "tasks": [],
        }

    captured: dict = {}

    async def _save_rendered_document(*_args, **kwargs):
        captured.update(kwargs)
        return _FileRef(file_id)

    monkeypatch.setattr(
        "presentation.v1.cockpit.routers.materialize_stub_summary",
        _summary,
    )
    monkeypatch.setattr(
        "presentation.v1.cockpit.routers.FileAccessService.save_rendered_document",
        _save_rendered_document,
    )

    async def _session_override():
        yield session

    app.dependency_overrides[get_session] = _session_override
    try:
        with patch.object(ModuleAccessService, "ensure_module", new=AsyncMock(return_value=None)):
            response = await client.post("/api/v1/cockpit/reports/summary-word")
    finally:
        app.dependency_overrides.pop(get_session, None)

    assert response.status_code == 200
    body = response.json()
    assert body["template_code"] == "cockpit.summary_word"
    assert body["file_id"] == str(file_id)
    assert body["download_path"] == f"/api/v1/cockpit/files/{file_id}"
    assert captured["organization_id"] is None
    assert captured["template_code"] == "cockpit.summary_word"
