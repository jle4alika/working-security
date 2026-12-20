"""API: пробный период 14 дней и сценарий mock checkout."""

from __future__ import annotations

import uuid
from datetime import UTC, datetime, timedelta
from unittest.mock import AsyncMock, MagicMock

import pytest
from fastapi import FastAPI
from httpx import AsyncClient
from sqlalchemy.exc import IntegrityError
from sqlalchemy.sql.selectable import Select

from common.exceptions.errors import AppError
from domains.ot.infrastructure.models import TrialEntitlementModel
from domains.ot.infrastructure.persistence.subscription_service import SubscriptionService
from infrastructure.postgres.session import get_session
from presentation.v1.billing.dependencies import get_billing_service


def _scalar_result(value):
    r = MagicMock()
    r.scalar_one_or_none.return_value = value
    return r


@pytest.mark.acceptance
@pytest.mark.asyncio
async def test_trial_start_sets_fourteen_days(client: AsyncClient, app: FastAPI) -> None:
    session = AsyncMock()
    session.execute = AsyncMock(return_value=_scalar_result(None))
    session.add = MagicMock()
    session.commit = AsyncMock()

    async def _session_override():
        yield session

    app.dependency_overrides[get_session] = _session_override
    try:
        response = await client.post("/api/v1/subscription/trial/start")
    finally:
        app.dependency_overrides.pop(get_session, None)

    assert response.status_code == 200
    body = response.json()
    assert body["days"] == 14
    assert session.add.call_count >= 2


@pytest.mark.acceptance
@pytest.mark.asyncio
async def test_mock_webhook_idempotent(client: AsyncClient, app: FastAPI) -> None:
    billing = AsyncMock()
    billing.complete_mock_payment = AsyncMock(
        return_value={"status": "already_completed", "pending_tariff": "t10"}
    )
    app.dependency_overrides[get_billing_service] = lambda: billing
    try:
        response = await client.post("/api/v1/billing/mock/complete/pay-1")
    finally:
        app.dependency_overrides.pop(get_billing_service, None)

    assert response.status_code == 200
    assert response.json()["status"] == "already_completed"
    billing.complete_mock_payment.assert_awaited_once()
    assert billing.complete_mock_payment.await_args.kwargs.get("user_id") is not None


@pytest.mark.asyncio
async def test_activate_pending_applies_tariff(client: AsyncClient, app: FastAPI) -> None:
    billing = AsyncMock()
    billing.activate_pending = AsyncMock(return_value={"tariff_code": "t20", "status": "active"})
    app.dependency_overrides[get_billing_service] = lambda: billing
    try:
        response = await client.post("/api/v1/subscription/activate-pending")
    finally:
        app.dependency_overrides.pop(get_billing_service, None)

    assert response.status_code == 200
    assert response.json()["tariff_code"] == "t20"
    billing.activate_pending.assert_awaited_once()


@pytest.mark.acceptance
@pytest.mark.asyncio
async def test_yookassa_webhook_idempotent(client: AsyncClient, app: FastAPI) -> None:
    billing = AsyncMock()
    billing.handle_yookassa_webhook = AsyncMock(
        return_value={"status": "already_completed", "pending_tariff": "t10"}
    )
    app.dependency_overrides[get_billing_service] = lambda: billing
    payload = {
        "event": "payment.succeeded",
        "object": {"id": "yk-test-payment", "status": "succeeded"},
    }
    try:
        response = await client.post("/api/v1/billing/yookassa/webhook", json=payload)
    finally:
        app.dependency_overrides.pop(get_billing_service, None)

    assert response.status_code == 200
    assert response.json()["status"] == "already_completed"
    billing.handle_yookassa_webhook.assert_awaited_once()


def _locks_trial(stmt: object) -> bool:
    if not isinstance(stmt, Select) or stmt._for_update_arg is None:
        return False
    entities = [item.get("entity") for item in stmt.column_descriptions]
    return TrialEntitlementModel in entities


@pytest.mark.asyncio
async def test_start_trial_locks_existing_row_without_second_period() -> None:
    user_id = uuid.uuid4()
    ends = datetime(2026, 6, 1, 12, 0, 0)
    existing = TrialEntitlementModel(
        user_id=user_id,
        started_at=ends - timedelta(days=14),
        ends_at=ends,
    )
    session = AsyncMock()
    session.execute = AsyncMock(return_value=_scalar_result(existing))
    session.add = MagicMock()
    session.commit = AsyncMock()

    result = await SubscriptionService(session).start_trial(user_id)

    assert _locks_trial(session.execute.await_args.args[0])
    session.add.assert_not_called()
    session.commit.assert_not_awaited()
    assert result == {"trial_ends_at": ends.isoformat(), "days": 14}


@pytest.mark.asyncio
async def test_parallel_start_trial_returns_existing_period_on_integrity_error() -> None:
    user_id = uuid.uuid4()
    ends = datetime(2026, 6, 1, 12, 0, 0)
    existing = TrialEntitlementModel(
        user_id=user_id,
        started_at=ends - timedelta(days=14),
        ends_at=ends,
    )
    session = AsyncMock()
    session.execute = AsyncMock(
        side_effect=[_scalar_result(None), _scalar_result(None), _scalar_result(existing)]
    )
    session.add = MagicMock()
    session.commit = AsyncMock(side_effect=IntegrityError("insert", {}, Exception("uq_user")))
    session.rollback = AsyncMock()

    result = await SubscriptionService(session).start_trial(user_id)

    assert _locks_trial(session.execute.await_args_list[0].args[0])
    assert _locks_trial(session.execute.await_args_list[2].args[0])
    session.rollback.assert_awaited_once()
    trial_adds = [
        call.args[0]
        for call in session.add.call_args_list
        if isinstance(call.args[0], TrialEntitlementModel)
    ]
    assert len(trial_adds) == 1
    assert result["trial_ends_at"] == ends.isoformat()
    assert result["trial_ends_at"] != trial_adds[0].ends_at.isoformat()
    assert result["days"] == 14


@pytest.mark.asyncio
async def test_select_trial_module_locks_row_before_choice() -> None:
    user_id = uuid.uuid4()
    now = datetime.now(UTC).replace(tzinfo=None)
    trial = TrialEntitlementModel(
        user_id=user_id,
        started_at=now,
        ends_at=now + timedelta(days=14),
        selected_module_code="M05",
    )
    session = AsyncMock()
    session.execute = AsyncMock(return_value=_scalar_result(trial))
    session.commit = AsyncMock()

    with pytest.raises(AppError, match="уже выбран"):
        await SubscriptionService(session).select_trial_module(user_id, "M01")

    assert _locks_trial(session.execute.await_args.args[0])
    assert trial.selected_module_code == "M05"
    session.commit.assert_not_awaited()


@pytest.mark.asyncio
async def test_select_trial_module_locks_trial_not_module_catalog() -> None:
    user_id = uuid.uuid4()
    now = datetime.now(UTC).replace(tzinfo=None)
    trial = TrialEntitlementModel(
        user_id=user_id,
        started_at=now,
        ends_at=now + timedelta(days=14),
    )
    session = AsyncMock()
    session.execute = AsyncMock(side_effect=[_scalar_result(trial), _scalar_result(MagicMock())])
    session.commit = AsyncMock()

    result = await SubscriptionService(session).select_trial_module(user_id, "m01")

    trial_stmt, module_stmt = (call.args[0] for call in session.execute.await_args_list)
    assert _locks_trial(trial_stmt)
    assert isinstance(module_stmt, Select)
    assert module_stmt._for_update_arg is None
    assert result == {"selected_module_code": "M01"}
    assert trial.selected_module_code == "M01"
