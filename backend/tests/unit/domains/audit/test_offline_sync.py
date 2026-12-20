"""Unit-тесты batch-sync М01."""

from __future__ import annotations

from datetime import datetime
from unittest.mock import AsyncMock, MagicMock
from uuid import uuid4

import pytest

from domains.ot.infrastructure.persistence.audit_offline_sync import sync_audit_batch
from domain.audit.policies import SyncConflictPolicy
from domains.ot.infrastructure.models import AuditInspectionModel


class _Scalars:
    def __init__(self, items: list) -> None:
        self._items = items

    def all(self) -> list:
        return self._items


class _ExecuteResult:
    def __init__(self, scalar=None, scalars: list | None = None) -> None:
        self._scalar = scalar
        self._scalars = scalars or []

    def scalar_one_or_none(self):
        return self._scalar

    def scalars(self) -> _Scalars:
        return _Scalars(self._scalars)


@pytest.mark.asyncio
async def test_sync_skips_stale_client_without_timestamp() -> None:
    org_id = uuid4()
    owner_id = uuid4()
    existing = AuditInspectionModel(
        id=uuid4(),
        organization_id=org_id,
        owner_user_id=owner_id,
        title="Сервер",
        status="active",
        payload={},
        client_id="c-1",
    )
    existing.updated_at = datetime(2026, 2, 1)

    session = MagicMock()
    session.add = MagicMock()
    session.flush = AsyncMock()

    async def execute(stmt):
        stmt_str = str(stmt)
        if "audit_inspections" in stmt_str and "client_id" in stmt_str:
            return _ExecuteResult(scalar=existing)
        if "audit_item_results" in stmt_str:
            return _ExecuteResult(scalars=[])
        return _ExecuteResult()

    session.execute = AsyncMock(side_effect=execute)

    result = await sync_audit_batch(
        session,
        organization_id=org_id,
        owner_user_id=owner_id,
        items=[
            {
                "client_id": "c-1",
                "title": "Клиент без метки",
                "status": "active",
            }
        ],
        policy=SyncConflictPolicy(),
    )

    assert result["synced_count"] == 0
    assert len(result["skipped"]) == 1
    assert result["skipped"][0]["reason"] == "conflict_server_kept"
    assert existing.title == "Сервер"


@pytest.mark.asyncio
async def test_sync_applies_when_incoming_is_newer() -> None:
    org_id = uuid4()
    owner_id = uuid4()
    existing = AuditInspectionModel(
        id=uuid4(),
        organization_id=org_id,
        owner_user_id=owner_id,
        title="Старое",
        status="active",
        payload={},
        client_id="c-2",
    )
    existing.updated_at = datetime(2026, 1, 1)

    session = MagicMock()
    session.add = MagicMock()
    session.flush = AsyncMock()

    async def execute(stmt):
        stmt_str = str(stmt)
        if "audit_inspections" in stmt_str:
            return _ExecuteResult(scalar=existing)
        if "audit_item_results" in stmt_str:
            return _ExecuteResult(scalars=[])
        return _ExecuteResult()

    session.execute = AsyncMock(side_effect=execute)

    result = await sync_audit_batch(
        session,
        organization_id=org_id,
        owner_user_id=owner_id,
        items=[
            {
                "client_id": "c-2",
                "title": "Новее",
                "updated_at": "2026-03-01T00:00:00Z",
            }
        ],
    )

    assert result["synced_count"] == 1
    assert existing.title == "Новее"
