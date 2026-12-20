"""API М13–М17: происшествия, наряды, план, СФР."""

from __future__ import annotations

from datetime import date
from unittest.mock import AsyncMock, MagicMock, patch
from uuid import uuid4

import pytest
from fastapi import FastAPI
from httpx import AsyncClient

from domains.ot.infrastructure.models import (
    OrganizationModel,
    SfrYearCaseModel,
    WorkPermitModel,
)
from domains.ot.infrastructure.persistence.module_access import ModuleAccessService
from domain.work_permits.validation import validate_permit_issue
from domain.sfr.calculations import calculate_limit_kopecks, summarize_case
from infrastructure.postgres.session import get_session


def _scalar_result(value):
    r = MagicMock()
    r.scalar_one_or_none.return_value = value
    return r


def _scalar_one_result(value):
    r = MagicMock()
    r.scalar_one.return_value = value
    return r


@pytest.mark.asyncio
async def test_issue_permit_blocked_without_participants(
    client: AsyncClient, app: FastAPI, sample_user_model
) -> None:
    org_id = uuid4()
    permit_id = uuid4()
    org = OrganizationModel(id=org_id, owner_user_id=sample_user_model.id, name="Org")
    permit = WorkPermitModel(
        id=permit_id,
        organization_id=org_id,
        owner_user_id=sample_user_model.id,
        title="Высота",
        status="active",
        payload={},
        workflow_status="draft",
        valid_from=date(2026, 1, 1),
        valid_until=date(2026, 1, 2),
    )
    session = AsyncMock()
    session.execute = AsyncMock(
        side_effect=[
            _scalar_result(org),
            _scalar_result(permit),
            MagicMock(scalars=MagicMock(return_value=[])),
        ]
    )

    async def _session_override():
        yield session

    app.dependency_overrides[get_session] = _session_override
    try:
        with patch.object(ModuleAccessService, "ensure_module", new=AsyncMock(return_value=None)):
            response = await client.post(f"/api/v1/orgs/{org_id}/work_permits/{permit_id}/issue")
    finally:
        app.dependency_overrides.pop(get_session, None)

    assert response.status_code == 400


def test_permit_validation_requires_checks() -> None:
    result = validate_permit_issue(
        workflow_status="draft",
        valid_from=date(2026, 1, 1),
        valid_until=date(2026, 1, 2),
        participants=[(str(uuid4()), "executor", False, True, True)],
    )
    assert not result.ready
    assert any("обучение" in b for b in result.blockers + result.participants[0].blockers)


def test_sfr_limit_calculation() -> None:
    limit = calculate_limit_kopecks(payroll_fund_kopecks=1_000_000, calculation_mode="rate_20")
    assert limit == 200_000
    summary = summarize_case(
        payroll_fund_kopecks=1_000_000,
        calculation_mode="rate_20",
        transfer_amounts=[150_000, 100_000],
    )
    assert summary["limit_exceeded"] is True
    assert summary["remaining_kopecks"] == 0


@pytest.mark.asyncio
async def test_sfr_transfer_recalculates(
    client: AsyncClient, app: FastAPI, sample_user_model
) -> None:
    org_id = uuid4()
    case_id = uuid4()
    org = OrganizationModel(id=org_id, owner_user_id=sample_user_model.id, name="Org")
    case = SfrYearCaseModel(
        id=case_id,
        organization_id=org_id,
        owner_user_id=sample_user_model.id,
        title="2026",
        status="active",
        payload={},
        fiscal_year=2026,
        calculation_mode="rate_20",
        payroll_fund_kopecks=1_000_000,
        calculated_limit_kopecks=200_000,
        used_amount_kopecks=0,
    )
    session = AsyncMock()
    transfers_mock = MagicMock()
    transfers_mock.scalars.return_value = [50_000]
    session.execute = AsyncMock(
        side_effect=[
            _scalar_result(org),
            _scalar_result(case),
            transfers_mock,
        ]
    )
    session.add = MagicMock()
    session.flush = AsyncMock()
    session.commit = AsyncMock()
    session.refresh = AsyncMock()

    async def _session_override():
        yield session

    app.dependency_overrides[get_session] = _session_override
    try:
        with patch.object(ModuleAccessService, "ensure_module", new=AsyncMock(return_value=None)):
            response = await client.post(
                f"/api/v1/orgs/{org_id}/sfr/{case_id}/transfers",
                json={"source_module": "training", "amount_kopecks": 50_000},
            )
    finally:
        app.dependency_overrides.pop(get_session, None)

    assert response.status_code == 201
    assert response.json()["calculation"]["used_amount_kopecks"] == 50_000
