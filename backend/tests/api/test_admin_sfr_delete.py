"""Admin: DELETE мероприятия СФР и запись в audit_log."""

from __future__ import annotations

from unittest.mock import AsyncMock, MagicMock
from uuid import uuid4

import pytest
from fastapi import FastAPI
from httpx import AsyncClient

from domains.ot.infrastructure.models import AuditLogModel, SfrActivityModel
from infrastructure.postgres.session import get_session


def _scalar_result(value):
    r = MagicMock()
    r.scalar_one_or_none.return_value = value
    return r


@pytest.mark.asyncio
async def test_admin_delete_sfr_activity_writes_audit(
    client: AsyncClient, app: FastAPI, sample_user_model
) -> None:
    sample_user_model.is_superuser = True
    activity_id = uuid4()
    row = SfrActivityModel(
        id=activity_id,
        code="ppe-01",
        title="СИЗ",
        norm_ref="347н",
        is_active=True,
    )
    session = AsyncMock()
    session.delete = AsyncMock()
    session.add = MagicMock()
    session.commit = AsyncMock()
    session.execute = AsyncMock(return_value=_scalar_result(row))

    async def _session_override():
        yield session

    app.dependency_overrides[get_session] = _session_override
    try:
        response = await client.delete(f"/api/v1/admin/sfr/activities/{activity_id}")
    finally:
        app.dependency_overrides.pop(get_session, None)

    assert response.status_code == 200
    assert response.json()["deleted"] is True
    session.delete.assert_called_once_with(row)
    audit_rows = [c[0][0] for c in session.add.call_args_list if isinstance(c[0][0], AuditLogModel)]
    assert len(audit_rows) == 1
    assert audit_rows[0].action == "admin.sfr_activity.delete"
    assert audit_rows[0].entity_id == str(activity_id)


@pytest.mark.asyncio
async def test_admin_delete_sfr_activity_404(
    client: AsyncClient, app: FastAPI, sample_user_model
) -> None:
    sample_user_model.is_superuser = True
    session = AsyncMock()
    session.execute = AsyncMock(return_value=_scalar_result(None))

    async def _session_override():
        yield session

    app.dependency_overrides[get_session] = _session_override
    try:
        response = await client.delete(f"/api/v1/admin/sfr/activities/{uuid4()}")
    finally:
        app.dependency_overrides.pop(get_session, None)

    assert response.status_code == 404
