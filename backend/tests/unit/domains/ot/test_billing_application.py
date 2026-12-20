"""Биллинг: идемпотентность mock/webhook, upgrade только active."""

from __future__ import annotations

import asyncio
import uuid
from unittest.mock import AsyncMock, MagicMock

import pytest
from sqlalchemy.sql.selectable import Select

from common.exceptions.errors import AppError, ForbiddenError
from domains.ot.infrastructure.models import PaymentModel, SubscriptionModel
from domains.ot.infrastructure.persistence.billing_application import BillingApplication


def _scalar(value):
    r = MagicMock()
    r.scalar_one_or_none.return_value = value
    return r


def _stmt_locks_payment_row(stmt: object) -> bool:
    if not isinstance(stmt, Select):
        return False
    return stmt._for_update_arg is not None


@pytest.mark.acceptance
@pytest.mark.asyncio
async def test_complete_mock_payment_idempotent() -> None:
    user_id = uuid.uuid4()
    pay = PaymentModel(
        user_id=user_id,
        external_id="pay-x",
        amount=5000,
        status="succeeded",
        tariff_code="t10",
        billing_period="month",
    )
    sub = SubscriptionModel(
        user_id=user_id,
        tariff_code="trial",
        status="pending_activation",
        pending_tariff_code="t10",
    )
    session = AsyncMock()
    session.execute = AsyncMock(side_effect=[_scalar(pay), _scalar(sub)])
    gateway = AsyncMock()
    billing = BillingApplication(session, gateway, return_url="http://test/return")

    result = await billing.complete_mock_payment("pay-x", user_id=user_id)

    assert result["status"] == "already_completed"
    session.commit.assert_not_awaited()


@pytest.mark.acceptance
@pytest.mark.asyncio
async def test_complete_mock_payment_rejects_other_user() -> None:
    pay = PaymentModel(
        user_id=uuid.uuid4(),
        external_id="pay-y",
        amount=5000,
        status="pending",
        tariff_code="t10",
        billing_period="month",
    )
    session = AsyncMock()
    session.execute = AsyncMock(return_value=_scalar(pay))
    billing = BillingApplication(session, AsyncMock(), return_url="http://test/return")

    with pytest.raises(ForbiddenError):
        await billing.complete_mock_payment("pay-y", user_id=uuid.uuid4())


@pytest.mark.asyncio
async def test_upgrade_requires_active_subscription() -> None:
    sub = SubscriptionModel(user_id=uuid.uuid4(), tariff_code="trial", status="trial")
    session = AsyncMock()
    session.execute = AsyncMock(return_value=_scalar(sub))
    billing = BillingApplication(session, AsyncMock(), return_url="http://test/return")

    with pytest.raises(AppError):
        await billing.upgrade_tariff(sub.user_id, "t20")


@pytest.mark.asyncio
async def test_successful_payment_sets_pending_without_activating_tariff() -> None:
    user_id = uuid.uuid4()
    pay = PaymentModel(
        user_id=user_id,
        external_id="pay-z",
        amount=7000,
        status="pending",
        tariff_code="t10",
        billing_period="month",
    )
    sub = SubscriptionModel(user_id=user_id, tariff_code="trial", status="trial")
    session = AsyncMock()
    session.execute = AsyncMock(side_effect=[_scalar(pay), _scalar(sub)])
    session.commit = AsyncMock()
    billing = BillingApplication(session, AsyncMock(), return_url="http://test/return")

    result = await billing.complete_mock_payment("pay-z", user_id=user_id)

    assert result["status"] == "succeeded"
    assert pay.status == "succeeded"
    assert sub.status == "pending_activation"
    assert sub.pending_tariff_code == "t10"
    assert sub.tariff_code == "trial"


@pytest.mark.asyncio
async def test_get_payment_for_update_uses_row_lock() -> None:
    session = AsyncMock()
    session.execute = AsyncMock(return_value=_scalar(None))
    billing = BillingApplication(session, AsyncMock(), return_url="http://test/return")
    await billing._get_payment_for_update("ext-lock")
    stmt = session.execute.await_args.args[0]
    assert _stmt_locks_payment_row(stmt)


@pytest.mark.asyncio
async def test_webhook_double_succeeded_single_activation_event() -> None:
    user_id = uuid.uuid4()
    pay = PaymentModel(
        user_id=user_id,
        external_id="yk-dup",
        amount=5000,
        status="pending",
        tariff_code="t20",
        billing_period="month",
    )
    sub = SubscriptionModel(
        user_id=user_id,
        tariff_code="t10",
        status="active",
        billing_period="month",
    )
    session = AsyncMock()
    session.execute = AsyncMock(
        side_effect=[_scalar(pay), _scalar(sub), _scalar(pay), _scalar(sub)]
    )
    session.commit = AsyncMock()
    publish = AsyncMock()
    billing = BillingApplication(
        session,
        AsyncMock(),
        return_url="http://test/return",
        publish_event=publish,
    )
    payload = {"event": "payment.succeeded", "object": {"id": "yk-dup", "status": "succeeded"}}

    first = await billing.handle_yookassa_webhook(payload)
    second = await billing.handle_yookassa_webhook(payload)

    assert first["status"] == "succeeded"
    assert second["status"] == "already_completed"
    assert pay.status == "succeeded"
    publish.assert_awaited_once()
    assert session.commit.await_count == 1


class _RowLockSession:
    """Имитация PostgreSQL: блокировка строки до commit после SELECT FOR UPDATE."""

    def __init__(self, pay: PaymentModel, sub: SubscriptionModel) -> None:
        self.pay = pay
        self.sub = sub
        self._lock = asyncio.Lock()
        self._holds_lock = False

    async def execute(self, stmt: object):
        if _stmt_locks_payment_row(stmt):
            await self._lock.acquire()
            self._holds_lock = True
            return _scalar(self.pay)
        if isinstance(stmt, Select):
            return _scalar(self.sub)
        return _scalar(None)

    async def commit(self) -> None:
        if self._holds_lock:
            self._lock.release()
            self._holds_lock = False


@pytest.mark.asyncio
async def test_concurrent_webhooks_only_one_activation() -> None:
    user_id = uuid.uuid4()
    pay = PaymentModel(
        user_id=user_id,
        external_id="yk-race",
        amount=9000,
        status="pending",
        tariff_code="t20",
        billing_period="year",
    )
    sub = SubscriptionModel(
        user_id=user_id,
        tariff_code="t10",
        status="active",
        billing_period="month",
    )
    session = _RowLockSession(pay, sub)
    publish = AsyncMock()
    billing = BillingApplication(
        session,  # type: ignore[arg-type]
        AsyncMock(),
        return_url="http://test/return",
        publish_event=publish,
    )
    payload = {"event": "payment.succeeded", "object": {"id": "yk-race", "status": "succeeded"}}

    async def _run():
        return await billing.handle_yookassa_webhook(payload)

    results = await asyncio.gather(_run(), _run())

    statuses = {r["status"] for r in results}
    assert statuses == {"succeeded", "already_completed"}
    publish.assert_awaited_once()
    assert pay.status == "succeeded"
