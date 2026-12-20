"""API М10: профессиональные риски."""

from __future__ import annotations

from unittest.mock import AsyncMock, MagicMock, patch
from uuid import uuid4

import pytest
from fastapi import FastAPI
from httpx import AsyncClient

from domains.ot.infrastructure.models import OrganizationModel, RiskCardModel
from domains.ot.infrastructure.persistence.module_access import ModuleAccessService
from infrastructure.postgres.session import get_session


def _scalar_result(value):
    r = MagicMock()
    r.scalar_one_or_none.return_value = value
    return r


@pytest.mark.asyncio
async def test_risk_score_endpoint_product(
    client: AsyncClient, app: FastAPI, sample_user_model
) -> None:
    org_id = uuid4()
    card_id = uuid4()
    org = OrganizationModel(id=org_id, owner_user_id=sample_user_model.id, name="Org")
    card = RiskCardModel(
        id=card_id,
        organization_id=org_id,
        owner_user_id=sample_user_model.id,
        title="Слесарь",
        status="active",
        payload={},
        severity=4,
        probability=5,
        position_title="Слесарь",
        hazard_code="H-1",
    )
    session = AsyncMock()
    session.execute = AsyncMock(
        side_effect=[_scalar_result(org), _scalar_result(card), _scalar_result(None)]
    )

    async def _session_override():
        yield session

    app.dependency_overrides[get_session] = _session_override
    try:
        with patch.object(ModuleAccessService, "ensure_module", new=AsyncMock(return_value=None)):
            response = await client.get(
                f"/api/v1/orgs/{org_id}/risk_assessment/{card_id}/score",
            )
    finally:
        app.dependency_overrides.pop(get_session, None)

    assert response.status_code == 200
    body = response.json()
    assert body["risk_score"] == 20
    assert body["risk_level"]["code"] == "extreme"
