"""Сквозные сценарии §8 / §11."""

from __future__ import annotations

from datetime import date
from unittest.mock import AsyncMock, MagicMock, patch
from uuid import uuid4

import pytest
from fastapi import FastAPI
from httpx import AsyncClient

from core.config import settings
from domains.ot.infrastructure.models import (
    OrganizationModel,
    WorkPermitModel,
    WorkPermitParticipantModel,
)
from domains.ot.infrastructure.persistence.module_access import ModuleAccessService
from infrastructure.events.in_process_bus import reset_in_process_bus_for_tests
from infrastructure.postgres.session import get_session
from infrastructure.rabbitmq.queue_names import (
    QUEUE_INCIDENT_CREATED,
    QUEUE_WORK_PERMIT_ISSUED,
)


def _scalar_result(value):
    r = MagicMock()
    r.scalar_one_or_none.return_value = value
    return r


def _scalars_all(values):
    r = MagicMock()
    r.scalars.return_value = values
    return r


@pytest.mark.asyncio
async def test_incident_created_publishes_domain_event(
    client: AsyncClient, app: FastAPI, sample_user_model, monkeypatch
) -> None:
    monkeypatch.setattr(settings, "EVENTS_ENABLED", False)
    bus = reset_in_process_bus_for_tests()
    org_id = uuid4()
    org = OrganizationModel(id=org_id, owner_user_id=sample_user_model.id, name="Org")
    session = AsyncMock()
    session.add = MagicMock()
    session.flush = AsyncMock()
    session.commit = AsyncMock()
    session.refresh = AsyncMock()

    async def _refresh(obj):
        if not getattr(obj, "id", None):
            obj.id = uuid4()

    session.refresh.side_effect = _refresh
    session.execute = AsyncMock(return_value=_scalar_result(org))

    async def _session_override():
        yield session

    app.dependency_overrides[get_session] = _session_override
    try:
        with patch.object(ModuleAccessService, "ensure_module", new=AsyncMock(return_value=None)):
            response = await client.post(
                f"/api/v1/orgs/{org_id}/incidents",
                json={"title": "Микротравма", "case_kind": "dangerous_situation"},
            )
    finally:
        app.dependency_overrides.pop(get_session, None)

    assert response.status_code == 201
    assert any(evt[0] == QUEUE_INCIDENT_CREATED for evt in bus.history)


@pytest.mark.asyncio
async def test_issue_permit_publishes_domain_event(
    client: AsyncClient, app: FastAPI, sample_user_model, monkeypatch
) -> None:
    monkeypatch.setattr(settings, "EVENTS_ENABLED", False)
    bus = reset_in_process_bus_for_tests()
    org_id = uuid4()
    permit_id = uuid4()
    emp_id = uuid4()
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
    part = WorkPermitParticipantModel(
        permit_id=permit_id,
        employee_id=emp_id,
        role="executor",
        training_ok=True,
        medical_ok=True,
        ppe_ok=True,
    )
    session = AsyncMock()
    session.execute = AsyncMock(
        side_effect=[
            _scalar_result(org),
            _scalar_result(permit),
            _scalars_all([part]),
        ]
    )
    session.commit = AsyncMock()
    session.refresh = AsyncMock()

    async def _session_override():
        yield session

    app.dependency_overrides[get_session] = _session_override
    try:
        with patch.object(ModuleAccessService, "ensure_module", new=AsyncMock(return_value=None)):
            response = await client.post(f"/api/v1/orgs/{org_id}/work_permits/{permit_id}/issue")
    finally:
        app.dependency_overrides.pop(get_session, None)

    assert response.status_code == 200
    assert any(evt[0] == QUEUE_WORK_PERMIT_ISSUED for evt in bus.history)
