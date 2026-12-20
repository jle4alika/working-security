"""API М09: прививки."""

from __future__ import annotations

from datetime import date, timedelta
from unittest.mock import AsyncMock, MagicMock, patch
from uuid import uuid4

import pytest
from fastapi import FastAPI
from httpx import AsyncClient

from domains.ot.infrastructure.models import OrganizationModel, VaccinationEventModel
from domains.ot.infrastructure.persistence.module_access import ModuleAccessService
from infrastructure.postgres.session import get_session


def _scalar_result(value):
    r = MagicMock()
    r.scalar_one_or_none.return_value = value
    return r


def _scalars_all(values):
    r = MagicMock()
    r.scalars.return_value = values
    return r


@pytest.mark.asyncio
async def test_vaccination_overdue_detected(
    client: AsyncClient, app: FastAPI, sample_user_model
) -> None:
    org_id = uuid4()
    org = OrganizationModel(id=org_id, owner_user_id=sample_user_model.id, name="Org")
    event = VaccinationEventModel(
        id=uuid4(),
        organization_id=org_id,
        owner_user_id=sample_user_model.id,
        title="Грипп",
        status="active",
        payload={},
        record_status="due",
        next_due_date=date.today() - timedelta(days=3),
    )
    session = AsyncMock()
    session.execute = AsyncMock(side_effect=[_scalar_result(org), _scalars_all([event])])

    async def _session_override():
        yield session

    app.dependency_overrides[get_session] = _session_override
    try:
        with patch.object(ModuleAccessService, "ensure_module", new=AsyncMock(return_value=None)):
            response = await client.get(f"/api/v1/orgs/{org_id}/vaccination/overdue")
    finally:
        app.dependency_overrides.pop(get_session, None)

    assert response.status_code == 200
    assert response.json()["count"] == 1
    assert response.json()["items"][0]["effective_record_status"] == "overdue"


def test_month_calendar_groups_iso_date_strings() -> None:
    from domain.vaccination.vaccination_logic import build_month_calendar

    months = build_month_calendar(
        [{"id": "1", "event_date": "2026-03-15", "next_due_date": "2026-11-02"}],
        year=2026,
    )
    by_month = {row["month"]: row["events"] for row in months}
    assert len(by_month[3]) == 1
    assert len(by_month[11]) == 1
    assert by_month[4] == []


@pytest.mark.asyncio
async def test_vaccination_calendar_accepts_saved_event_dates(
    client: AsyncClient, app: FastAPI, sample_user_model
) -> None:
    org_id = uuid4()
    org = OrganizationModel(id=org_id, owner_user_id=sample_user_model.id, name="Org")
    event = VaccinationEventModel(
        id=uuid4(),
        organization_id=org_id,
        owner_user_id=sample_user_model.id,
        title="Грипп",
        status="active",
        payload={},
        record_status="done",
        event_date=date(2026, 3, 15),
    )
    session = AsyncMock()
    session.execute = AsyncMock(side_effect=[_scalar_result(org), _scalars_all([event])])

    async def _session_override():
        yield session

    app.dependency_overrides[get_session] = _session_override
    try:
        with patch.object(ModuleAccessService, "ensure_module", new=AsyncMock(return_value=None)):
            response = await client.get(
                f"/api/v1/orgs/{org_id}/vaccination/calendar",
                params={"year": 2026},
            )
    finally:
        app.dependency_overrides.pop(get_session, None)

    assert response.status_code == 200
    months = response.json()["months"]
    march = next(row for row in months if row["month"] == 3)
    assert len(march["events"]) == 1
    assert march["events"][0]["title"] == "Грипп"
