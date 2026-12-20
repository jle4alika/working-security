import pytest
from httpx import ASGITransport, AsyncClient

from api.app import app


@pytest.mark.asyncio
async def test_public_billing_has_five_tariffs():
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        r = await client.get("/api/v1/public/billing?period=month")
    assert r.status_code == 200
    data = r.json()
    assert data["trial_days"] == 14
    assert len(data["tariffs"]) == 5
    assert len(data["modules"]) == 21
