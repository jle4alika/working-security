from __future__ import annotations

from unittest.mock import AsyncMock, MagicMock

import pytest
from fastapi import FastAPI
from httpx import AsyncClient

from domains.ot.infrastructure.models import FaqEntryModel, ModuleDefinitionModel, TariffPlanModel
from infrastructure.postgres.session import get_session


def _rows_result(items):
    r = MagicMock()
    r.scalars.return_value.all.return_value = items
    return r


@pytest.mark.asyncio
async def test_public_billing_has_five_tariffs(client: AsyncClient, app: FastAPI) -> None:
    tariffs = [
        TariffPlanModel(
            code=f"t{i}",
            name=f"Тариф {i}",
            org_limit=i * 5,
            monthly_price=1000 * i,
            yearly_price=10000 * i,
            sort_order=i,
        )
        for i in range(1, 6)
    ]
    modules = [
        ModuleDefinitionModel(
            code=f"M{i:02d}",
            group_key="g",
            title=f"Модуль {i}",
            slug=f"m{i:02d}",
        )
        for i in range(1, 22)
    ]
    faq = [FaqEntryModel(question="Q", answer_html="<p>A</p>", sort_order=1)]

    session = AsyncMock()
    session.execute = AsyncMock(
        side_effect=[_rows_result(tariffs), _rows_result(modules), _rows_result(faq)]
    )

    async def _session_override():
        yield session

    app.dependency_overrides[get_session] = _session_override
    try:
        response = await client.get("/api/v1/public/billing?period=month")
    finally:
        app.dependency_overrides.pop(get_session, None)

    assert response.status_code == 200
    data = response.json()
    assert data["trial_days"] == 14
    assert len(data["tariffs"]) == 5
    assert len(data["modules"]) == 21