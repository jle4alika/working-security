"""Приёмка волны 2: admin DELETE чек-листа/СФР и 404 неизвестного reference-import."""

from __future__ import annotations

from unittest.mock import AsyncMock, MagicMock
from uuid import uuid4

import pytest
from fastapi import FastAPI
from httpx import AsyncClient

from domains.ot.infrastructure.models import AuditChecklistItemModel, SfrActivityModel
from infrastructure.postgres.session import get_session


def _scalar_result(value):
    r = MagicMock()
    r.scalar_one_or_none.return_value = value
    return r


def _override_session(app: FastAPI, session) -> None:
    async def _override():
        yield session

    app.dependency_overrides[get_session] = _override


@pytest.mark.acceptance
@pytest.mark.asyncio
async def test_acceptance_admin_checklist_delete(
    client: AsyncClient, app: FastAPI, sample_user_model
) -> None:
    sample_user_model.is_superuser = True
    item_id = uuid4()
    row = AuditChecklistItemModel(
        id=item_id,
        text="Пункт приёмки",
        industry_block="general",
        penalties={},
    )
    session = AsyncMock()
    session.delete = AsyncMock()
    session.add = MagicMock()
    session.commit = AsyncMock()
    session.execute = AsyncMock(return_value=_scalar_result(row))
    _override_session(app, session)
    try:
        response = await client.delete(f"/api/v1/admin/audit-checklist/{item_id}")
    finally:
        app.dependency_overrides.pop(get_session, None)

    assert response.status_code == 200
    assert response.json() == {"deleted": True, "id": str(item_id)}


@pytest.mark.acceptance
@pytest.mark.asyncio
async def test_acceptance_reference_import_unknown_kind_404(
    client: AsyncClient, app: FastAPI, sample_user_model
) -> None:
    sample_user_model.is_superuser = True
    _override_session(app, AsyncMock())
    try:
        response = await client.post(
            "/api/v1/admin/reference-imports/unknown_kind/validate",
            files={"file": ("demo.json", b'{"demo": true}', "application/json")},
        )
    finally:
        app.dependency_overrides.pop(get_session, None)

    assert response.status_code == 404


@pytest.mark.acceptance
@pytest.mark.asyncio
async def test_acceptance_admin_sfr_activity_delete(
    client: AsyncClient, app: FastAPI, sample_user_model
) -> None:
    sample_user_model.is_superuser = True
    activity_id = uuid4()
    row = SfrActivityModel(
        id=activity_id,
        code="acc-01",
        title="Приёмка",
        norm_ref="",
        is_active=True,
    )
    session = AsyncMock()
    session.delete = AsyncMock()
    session.add = MagicMock()
    session.commit = AsyncMock()
    session.execute = AsyncMock(return_value=_scalar_result(row))
    _override_session(app, session)
    try:
        response = await client.delete(f"/api/v1/admin/sfr/activities/{activity_id}")
    finally:
        app.dependency_overrides.pop(get_session, None)

    assert response.status_code == 200
    assert response.json()["deleted"] is True
