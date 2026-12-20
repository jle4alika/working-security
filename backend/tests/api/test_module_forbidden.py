"""API: 403 при отсутствии доступа к модулю (М01)."""

from __future__ import annotations

from unittest.mock import AsyncMock, MagicMock, patch
from uuid import uuid4

import pytest
from fastapi import FastAPI
from httpx import AsyncClient

from common.exceptions.errors import ForbiddenError
from domains.ot.infrastructure.models import OrganizationModel
from domains.ot.infrastructure.persistence.module_access import ModuleAccessService
from infrastructure.postgres.session import get_session


def _scalar_result(value):
    r = MagicMock()
    r.scalar_one_or_none.return_value = value
    return r


@pytest.mark.asyncio
async def test_audit_sync_returns_403_without_module(
    client: AsyncClient, app: FastAPI, sample_user_model
) -> None:
    org_id = uuid4()
    org = OrganizationModel(id=org_id, owner_user_id=sample_user_model.id, name="Тест")
    session = AsyncMock()
    session.execute = AsyncMock(return_value=_scalar_result(org))
    session.add = MagicMock()
    session.commit = AsyncMock()

    async def _session_override():
        yield session

    app.dependency_overrides[get_session] = _session_override
    try:
        with patch.object(
            ModuleAccessService,
            "ensure_module",
            new=AsyncMock(side_effect=ForbiddenError("Модуль недоступен по текущей подписке")),
        ):
            response = await client.post(
                f"/api/v1/orgs/{org_id}/audits/sync",
                json={"items": [{"title": "x"}]},
            )
    finally:
        app.dependency_overrides.pop(get_session, None)

    assert response.status_code == 403
