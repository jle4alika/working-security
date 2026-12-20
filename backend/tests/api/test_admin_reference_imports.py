"""Admin: каркас импорта справочников приложений Б/Г."""

from __future__ import annotations

import json
from datetime import UTC, datetime
from pathlib import Path
from unittest.mock import AsyncMock, MagicMock
from uuid import uuid4

import pytest
from httpx import AsyncClient

from domains.ot.infrastructure.models import ReferenceEditionModel, ReferenceImportJobModel
from infrastructure.postgres.session import get_session

_DEMO = Path(__file__).resolve().parents[2] / "api" / "data" / "demo_packs"


@pytest.fixture
def admin_user(sample_user_model):
    sample_user_model.is_superuser = True
    return sample_user_model


def _demo_bytes(name: str) -> bytes:
    return (_DEMO / name).read_bytes()


def _override_session(app, session) -> None:
    async def _override():
        yield session

    app.dependency_overrides[get_session] = _override


@pytest.mark.asyncio
async def test_unknown_kind_returns_404(client: AsyncClient, admin_user, app) -> None:
    _override_session(app, AsyncMock())
    try:
        response = await client.post(
            "/api/v1/admin/reference-imports/unknown_kind/validate",
            files={"file": ("demo.json", b'{"demo": true}', "application/json")},
        )
    finally:
        app.dependency_overrides.pop(get_session, None)
    assert response.status_code == 404


@pytest.mark.asyncio
async def test_non_admin_cannot_validate(client: AsyncClient) -> None:
    response = await client.post(
        "/api/v1/admin/reference-imports/appendix_g_exam_questions/validate",
        files={"file": ("demo.json", b'{"questions": []}', "application/json")},
    )
    assert response.status_code == 403


@pytest.mark.asyncio
async def test_validate_demo_exam_questions(client: AsyncClient, admin_user, app) -> None:
    _override_session(app, AsyncMock())
    try:
        response = await client.post(
            "/api/v1/admin/reference-imports/appendix_g_exam_questions/validate",
            files={
                "file": (
                    "appendix_g_exam_questions_demo.json",
                    _demo_bytes("appendix_g_exam_questions_demo.json"),
                    "application/json",
                )
            },
        )
    finally:
        app.dependency_overrides.pop(get_session, None)
    assert response.status_code == 200
    body = response.json()
    assert body["valid"] is True
    assert body["errors"] == []
    assert body["summary"]["row_count"] >= 7


@pytest.mark.asyncio
async def test_apply_requires_edition(client: AsyncClient, admin_user, app) -> None:
    session = AsyncMock()

    async def _override():
        yield session

    app.dependency_overrides[get_session] = _override
    try:
        response = await client.post(
            "/api/v1/admin/reference-imports/appendix_g_employees/apply",
            files={
                "file": (
                    "appendix_g_employees_demo.json",
                    _demo_bytes("appendix_g_employees_demo.json"),
                    "application/json",
                )
            },
        )
    finally:
        app.dependency_overrides.pop(get_session, None)
    assert response.status_code == 400


@pytest.mark.asyncio
async def test_apply_and_get_job(client: AsyncClient, admin_user, app) -> None:
    edition_id = uuid4()
    edition = ReferenceEditionModel(id=edition_id, code="app_b", version="2025.1")
    stored: dict = {}

    session = MagicMock()
    session.commit = AsyncMock()
    session.flush = AsyncMock()
    session.refresh = AsyncMock()

    def _add(obj):
        if getattr(obj, "id", None) is None:
            obj.id = uuid4()
        obj.updated_at = datetime.now(UTC).replace(tzinfo=None)
        stored["job"] = obj

    session.add = MagicMock(side_effect=_add)

    async def execute(stmt):
        result = MagicMock()
        text = str(stmt)
        if "reference_editions" in text:
            result.scalar_one_or_none.return_value = edition
            return result
        if "reference_import_jobs" in text:
            result.scalar_one_or_none.return_value = stored.get("job")
            return result
        result.scalar_one_or_none.return_value = None
        return result

    session.execute = AsyncMock(side_effect=execute)

    async def _override():
        yield session

    app.dependency_overrides[get_session] = _override
    try:
        apply_response = await client.post(
            "/api/v1/admin/reference-imports/appendix_g_employees/apply",
            data={"edition_code": "app_b", "edition_version": "2025.1"},
            files={
                "file": (
                    "appendix_g_employees_demo.json",
                    _demo_bytes("appendix_g_employees_demo.json"),
                    "application/json",
                )
            },
        )
        assert apply_response.status_code == 200
        job_id = apply_response.json()["job_id"]
        assert apply_response.json()["status"] == "done"
        get_response = await client.get(f"/api/v1/admin/reference-imports/jobs/{job_id}")
    finally:
        app.dependency_overrides.pop(get_session, None)

    assert get_response.status_code == 200
    body = get_response.json()
    assert body["kind"] == "appendix_g_employees"
    assert body["status"] == "done"
    assert body["edition_id"] == str(edition_id)
    assert isinstance(stored["job"], ReferenceImportJobModel)
    stats = stored["job"].stats or {}
    assert stats.get("committed_to_target") is True
    json.loads(_demo_bytes("appendix_g_employees_demo.json"))
