"""API М02: нарушения, просрочка, Word предписания."""

from __future__ import annotations

from datetime import date
from unittest.mock import AsyncMock, MagicMock, patch
from uuid import uuid4

import pytest
from fastapi import FastAPI
from httpx import AsyncClient

from domains.ot.infrastructure.models import OrganizationModel, PrescriptionRoundModel
from domains.ot.infrastructure.persistence.module_access import ModuleAccessService
from infrastructure.postgres.session import get_session


def _scalar_result(value):
    r = MagicMock()
    r.scalar_one_or_none.return_value = value
    return r


class _Scalars:
    def __init__(self, items: list) -> None:
        self._items = items

    def all(self) -> list:
        return self._items


def _execute_result(scalar=None, scalars: list | None = None):
    r = MagicMock()
    r.scalar_one_or_none.return_value = scalar
    r.scalars.return_value = _Scalars(scalars or [])
    return r


@pytest.mark.asyncio
async def test_create_violation_marks_overdue_in_response(
    client: AsyncClient, app: FastAPI, sample_user_model, monkeypatch
) -> None:
    org_id = uuid4()
    round_id = uuid4()
    org = OrganizationModel(id=org_id, owner_user_id=sample_user_model.id, name="Org")
    round_row = PrescriptionRoundModel(
        id=round_id,
        organization_id=org_id,
        owner_user_id=sample_user_model.id,
        title="Обход I",
        status="open",
        stage="I",
        payload={},
    )
    session = AsyncMock()
    session.execute = AsyncMock(
        side_effect=[
            _scalar_result(org),
            _scalar_result(round_row),
        ]
    )
    session.add = MagicMock()
    session.commit = AsyncMock()

    async def _refresh(obj):
        if not getattr(obj, "id", None):
            obj.id = uuid4()

    session.refresh = AsyncMock(side_effect=_refresh)

    async def _session_override():
        yield session

    monkeypatch.setattr(
        "presentation.v1.prescriptions.routers._today",
        lambda: date(2026, 6, 1),
    )

    app.dependency_overrides[get_session] = _session_override
    try:
        with patch.object(ModuleAccessService, "ensure_module", new=AsyncMock(return_value=None)):
            response = await client.post(
                f"/api/v1/orgs/{org_id}/prescriptions/{round_id}/violations",
                json={
                    "department_name": "Склад",
                    "measure": "Убрать завалы",
                    "due_date": "2026-05-01",
                },
            )
    finally:
        app.dependency_overrides.pop(get_session, None)

    assert response.status_code == 201
    assert response.json()["overdue"] is True


@pytest.mark.asyncio
async def test_prescription_word_sync_returns_file(
    client: AsyncClient, app: FastAPI, sample_user_model, monkeypatch
) -> None:
    org_id = uuid4()
    round_id = uuid4()
    org = OrganizationModel(id=org_id, owner_user_id=sample_user_model.id, name="Org")
    round_row = PrescriptionRoundModel(
        id=round_id,
        organization_id=org_id,
        owner_user_id=sample_user_model.id,
        title="Обход",
        status="open",
        stage="II",
        payload={},
    )
    file_id = uuid4()
    session = AsyncMock()
    session.execute = AsyncMock(
        side_effect=[
            _scalar_result(org),
            _scalar_result(round_row),
            _execute_result(scalars=[]),
        ]
    )
    session.commit = AsyncMock()

    async def _session_override():
        yield session

    class _FileRef:
        id = file_id
        size_bytes = 100
        mime_type = "application/vnd.openxmlformats-officedocument.wordprocessingml.document"

    async def _save_rendered_document(*_a, **_kw):
        return _FileRef()

    monkeypatch.setattr(
        "presentation.v1.prescriptions.routers.FileAccessService.save_rendered_document",
        _save_rendered_document,
    )

    app.dependency_overrides[get_session] = _session_override
    try:
        with patch.object(ModuleAccessService, "ensure_module", new=AsyncMock(return_value=None)):
            response = await client.post(
                f"/api/v1/orgs/{org_id}/prescriptions/{round_id}/documents/word"
            )
    finally:
        app.dependency_overrides.pop(get_session, None)

    assert response.status_code == 200
    body = response.json()
    assert body["async"] is False
    assert str(file_id) in body["download_path"]
    assert str(org_id) in body["download_path"]
