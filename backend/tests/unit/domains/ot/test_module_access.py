"""Доступ к модулям: trial, расширенные M18–M21, тариф."""

from __future__ import annotations

import uuid
from datetime import UTC, datetime, timedelta
from unittest.mock import AsyncMock, MagicMock

import pytest

from domains.ot.infrastructure.models import (
    ModuleDefinitionModel,
    SubscriptionModel,
    TariffModuleAccessModel,
    TariffPlanModel,
    TrialEntitlementModel,
)
from domains.ot.infrastructure.persistence.module_access import EXTENDED_CODES, ModuleAccessService


def _result(value):
    r = MagicMock()
    r.scalar_one_or_none.return_value = value
    r.scalar_one.return_value = value
    return r


@pytest.mark.asyncio
async def test_trial_allows_m05_m15_and_selected_module() -> None:
    user_id = uuid.uuid4()
    trial = TrialEntitlementModel(
        user_id=user_id,
        started_at=datetime.now(UTC).replace(tzinfo=None),
        ends_at=datetime.now(UTC).replace(tzinfo=None) + timedelta(days=14),
        selected_module_code="M01",
    )
    session = AsyncMock()

    call_idx = {"n": 0}

    async def _execute(*_args, **_kwargs):
        call_idx["n"] += 1
        if call_idx["n"] % 2 == 1:
            return _result(None)
        return _result(trial)

    session.execute = AsyncMock(side_effect=_execute)
    svc = ModuleAccessService(session)
    assert await svc.can_use_module(user_id, "M05")
    assert await svc.can_use_module(user_id, "M15")
    assert await svc.can_use_module(user_id, "M01")
    assert not await svc.can_use_module(user_id, "M02")


@pytest.mark.asyncio
async def test_extended_modules_blocked_on_junior_tariff() -> None:
    user_id = uuid.uuid4()
    plan = TariffPlanModel(code="t5", includes_extended_modules=False, org_limit=5)
    sub = SubscriptionModel(user_id=user_id, tariff_code="t5", status="active")
    session = AsyncMock()
    for code in EXTENDED_CODES:
        session.execute = AsyncMock(side_effect=[_result(sub), _result(plan)])
        svc = ModuleAccessService(session)
        assert not await svc.can_use_module(user_id, code), code


@pytest.mark.asyncio
async def test_extended_modules_allowed_on_t20() -> None:
    user_id = uuid.uuid4()
    plan = TariffPlanModel(code="t20", includes_extended_modules=True, org_limit=20)
    mod = ModuleDefinitionModel(code="M18", is_extended=True)
    access = TariffModuleAccessModel(enabled=True)
    sub = SubscriptionModel(user_id=user_id, tariff_code="t20", status="active")
    session = AsyncMock()
    session.execute = AsyncMock(
        side_effect=[_result(sub), _result(plan), _result(mod), _result(plan), _result(access)]
    )
    svc = ModuleAccessService(session)
    assert await svc.can_use_module(user_id, "M18")


@pytest.mark.asyncio
async def test_pending_activation_keeps_trial_module_access() -> None:
    user_id = uuid.uuid4()
    sub = SubscriptionModel(
        user_id=user_id,
        tariff_code="trial",
        status="pending_activation",
        pending_tariff_code="t10",
    )
    trial = TrialEntitlementModel(
        user_id=user_id,
        started_at=datetime.now(UTC).replace(tzinfo=None),
        ends_at=datetime.now(UTC).replace(tzinfo=None) + timedelta(days=14),
        selected_module_code="M01",
    )
    session = AsyncMock()
    call_idx = {"n": 0}

    async def _execute(*_args, **_kwargs):
        call_idx["n"] += 1
        if call_idx["n"] % 2 == 1:
            return _result(sub)
        return _result(trial)

    session.execute = AsyncMock(side_effect=_execute)
    svc = ModuleAccessService(session)
    assert await svc.can_use_module(user_id, "M05")
    assert await svc.can_use_module(user_id, "M01")
    assert not await svc.can_use_module(user_id, "M02")
    assert not await svc.can_use_module(user_id, "M18")


@pytest.mark.asyncio
async def test_pending_tariff_not_applied_before_activate() -> None:
    user_id = uuid.uuid4()
    sub = SubscriptionModel(
        user_id=user_id,
        tariff_code="trial",
        status="pending_activation",
        pending_tariff_code="t20",
    )
    trial = TrialEntitlementModel(
        user_id=user_id,
        started_at=datetime.now(UTC).replace(tzinfo=None),
        ends_at=datetime.now(UTC).replace(tzinfo=None) - timedelta(days=1),
        selected_module_code="M01",
    )
    session = AsyncMock()
    session.execute = AsyncMock(side_effect=[_result(sub), _result(trial)])
    svc = ModuleAccessService(session)
    assert not await svc.can_use_module(user_id, "M18")


@pytest.mark.asyncio
async def test_active_subscription_past_period_end_becomes_expired() -> None:
    user_id = uuid.uuid4()
    yesterday = datetime.now(UTC).replace(tzinfo=None) - timedelta(days=1)
    sub = SubscriptionModel(
        user_id=user_id,
        tariff_code="t10",
        status="active",
        period_end=yesterday,
    )
    session = AsyncMock()
    session.commit = AsyncMock()
    session.execute = AsyncMock(return_value=_result(sub))
    svc = ModuleAccessService(session)
    assert not await svc.can_use_module(user_id, "M01")
    assert sub.status == "expired"
    session.commit.assert_awaited()
