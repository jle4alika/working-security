"""Экспорт Word/Excel М09, М10: краткая выгрузка в files."""

from __future__ import annotations

from datetime import date
from unittest.mock import AsyncMock, MagicMock, patch
from uuid import uuid4

import pytest
from fastapi import FastAPI
from httpx import AsyncClient

from domains.ot.infrastructure.models import (
    OrganizationModel,
    RiskCardModel,
    VaccinationEventModel,
)
from domains.ot.infrastructure.persistence.module_access import ModuleAccessService
from infrastructure.postgres.session import get_session


def _scalar_result(value):
    r = MagicMock()
    r.scalar_one_or_none.return_value = value
    return r


class _FileRef:
    def __init__(self, file_id) -> None:
        self.id = file_id
        self.size_bytes = 200
        self.mime_type = "application/octet-stream"


@pytest.mark.asyncio
@pytest.mark.parametrize(
    "path_suffix,template_code",
    [
        ("documents/word", "vaccination.event_word"),
        ("documents/excel", "vaccination.event_xlsx"),
    ],
)
async def test_vaccination_event_document_export(
    client: AsyncClient,
    app: FastAPI,
    sample_user_model,
    monkeypatch,
    path_suffix: str,
    template_code: str,
) -> None:
    org_id = uuid4()
    event_id = uuid4()
    org = OrganizationModel(id=org_id, owner_user_id=sample_user_model.id, name="Org")
    event = VaccinationEventModel(
        id=event_id,
        organization_id=org_id,
        owner_user_id=sample_user_model.id,
        title="Грипп",
        status="active",
        employee_id=None,
        vaccine_code="flu",
        event_date=date(2026, 10, 1),
        record_status="done",
        next_due_date=date(2027, 10, 1),
        dose_number=1,
        schedule_year=2026,
        payload={},
    )
    file_id = uuid4()
    session = AsyncMock()
    session.execute = AsyncMock(
        side_effect=[
            _scalar_result(org),
            _scalar_result(event),
        ]
    )
    session.commit = AsyncMock()
    captured: dict = {}

    async def _save_rendered_document(*_args, **kwargs):
        captured.update(kwargs)
        return _FileRef(file_id)

    monkeypatch.setattr(
        "presentation.v1.vaccination.routers.FileAccessService.save_rendered_document",
        _save_rendered_document,
    )

    async def _session_override():
        yield session

    app.dependency_overrides[get_session] = _session_override
    try:
        with patch.object(ModuleAccessService, "ensure_module", new=AsyncMock(return_value=None)):
            response = await client.post(
                f"/api/v1/orgs/{org_id}/vaccination/{event_id}/{path_suffix}"
            )
    finally:
        app.dependency_overrides.pop(get_session, None)

    assert response.status_code == 200
    body = response.json()
    assert body["template_code"] == template_code
    assert str(file_id) in body["download_path"]
    assert captured["template_code"] == template_code
    assert captured["context"]["event_id"] == str(event_id)
    assert captured["context"]["vaccine_code"] == "flu"


@pytest.mark.asyncio
@pytest.mark.parametrize(
    "path_suffix,template_code",
    [
        ("documents/word", "risk_assessment.card_word"),
        ("documents/excel", "risk_assessment.card_xlsx"),
    ],
)
async def test_risk_card_document_export(
    client: AsyncClient,
    app: FastAPI,
    sample_user_model,
    monkeypatch,
    path_suffix: str,
    template_code: str,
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
        position_title="Слесарь",
        hazard_code="mech",
        severity=3,
        probability=2,
        residual_severity=None,
        residual_probability=None,
        control_measures=[],
        payload={},
    )
    file_id = uuid4()
    session = AsyncMock()
    session.execute = AsyncMock(
        side_effect=[
            _scalar_result(org),
            _scalar_result(card),
            _scalar_result(None),
        ]
    )
    session.commit = AsyncMock()
    captured: dict = {}

    async def _save_rendered_document(*_args, **kwargs):
        captured.update(kwargs)
        return _FileRef(file_id)

    monkeypatch.setattr(
        "presentation.v1.risk_assessment.routers.FileAccessService.save_rendered_document",
        _save_rendered_document,
    )

    async def _session_override():
        yield session

    app.dependency_overrides[get_session] = _session_override
    try:
        with patch.object(ModuleAccessService, "ensure_module", new=AsyncMock(return_value=None)):
            response = await client.post(
                f"/api/v1/orgs/{org_id}/risk_assessment/{card_id}/{path_suffix}"
            )
    finally:
        app.dependency_overrides.pop(get_session, None)

    assert response.status_code == 200
    body = response.json()
    assert body["template_code"] == template_code
    assert captured["template_code"] == template_code
    assert captured["context"]["card_id"] == str(card_id)
    assert captured["context"]["risk_score"] == 6
