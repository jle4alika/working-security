"""Экспорт Word/Excel М06: краткая выгрузка в files."""

from __future__ import annotations

from unittest.mock import AsyncMock, MagicMock, patch
from uuid import uuid4

import pytest
from fastapi import FastAPI
from httpx import AsyncClient

from domains.ot.infrastructure.models import (
    CurriculumProgramModel,
    EmployeeModel,
    InternshipOrderModel,
    OrganizationModel,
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
        ("documents/word", "curricula.program_word"),
        ("documents/excel", "curricula.program_xlsx"),
    ],
)
async def test_curriculum_program_document_export(
    client: AsyncClient,
    app: FastAPI,
    sample_user_model,
    monkeypatch,
    path_suffix: str,
    template_code: str,
) -> None:
    org_id = uuid4()
    program_id = uuid4()
    org = OrganizationModel(id=org_id, owner_user_id=sample_user_model.id, name="Org")
    program = CurriculumProgramModel(
        id=program_id,
        organization_id=org_id,
        owner_user_id=sample_user_model.id,
        title="Программа Б",
        status="active",
        payload={},
        program_type="b",
        workflow_status="draft",
        total_hours=16,
        practice_percent=25,
    )
    file_id = uuid4()
    session = AsyncMock()
    session.execute = AsyncMock(side_effect=[_scalar_result(org), _scalar_result(program)])
    session.commit = AsyncMock()
    captured: dict = {}

    async def _save_rendered_document(*_args, **kwargs):
        captured.update(kwargs)
        return _FileRef(file_id)

    monkeypatch.setattr(
        "presentation.v1.curricula.routers.FileAccessService.save_rendered_document",
        _save_rendered_document,
    )

    async def _session_override():
        yield session

    app.dependency_overrides[get_session] = _session_override
    try:
        with patch.object(ModuleAccessService, "ensure_module", new=AsyncMock(return_value=None)):
            response = await client.post(
                f"/api/v1/orgs/{org_id}/curricula/{program_id}/{path_suffix}"
            )
    finally:
        app.dependency_overrides.pop(get_session, None)

    assert response.status_code == 200
    body = response.json()
    assert body["template_code"] == template_code
    assert str(file_id) in body["download_path"]
    assert captured["template_code"] == template_code
    assert captured["context"]["program_id"] == str(program_id)
    assert captured["context"]["total_hours"] == 16


@pytest.mark.asyncio
@pytest.mark.parametrize(
    "path_suffix,template_code",
    [
        ("documents/word", "curricula.internship_word"),
        ("documents/excel", "curricula.internship_xlsx"),
    ],
)
async def test_curriculum_internship_document_export(
    client: AsyncClient,
    app: FastAPI,
    sample_user_model,
    monkeypatch,
    path_suffix: str,
    template_code: str,
) -> None:
    org_id = uuid4()
    order_id = uuid4()
    employee_id = uuid4()
    org = OrganizationModel(id=org_id, owner_user_id=sample_user_model.id, name="Org")
    order = InternshipOrderModel(
        id=order_id,
        organization_id=org_id,
        owner_user_id=sample_user_model.id,
        title="Стажировка слесаря",
        status="open",
        payload={},
        employee_id=employee_id,
        program_id=None,
        required_shifts=2,
    )
    employee = EmployeeModel(
        id=employee_id,
        organization_id=org_id,
        full_name="Иванов",
        position_title="Слесарь",
    )
    file_id = uuid4()
    session = AsyncMock()
    session.execute = AsyncMock(
        side_effect=[
            _scalar_result(org),
            _scalar_result(order),
            _scalar_result(employee),
        ]
    )
    session.commit = AsyncMock()
    captured: dict = {}

    async def _save_rendered_document(*_args, **kwargs):
        captured.update(kwargs)
        return _FileRef(file_id)

    monkeypatch.setattr(
        "presentation.v1.curricula.routers.FileAccessService.save_rendered_document",
        _save_rendered_document,
    )

    async def _session_override():
        yield session

    app.dependency_overrides[get_session] = _session_override
    try:
        with patch.object(ModuleAccessService, "ensure_module", new=AsyncMock(return_value=None)):
            response = await client.post(
                f"/api/v1/orgs/{org_id}/curricula/internships/{order_id}/{path_suffix}"
            )
    finally:
        app.dependency_overrides.pop(get_session, None)

    assert response.status_code == 200
    body = response.json()
    assert body["template_code"] == template_code
    assert captured["template_code"] == template_code
    assert captured["context"]["order_id"] == str(order_id)
    assert captured["context"]["employee_name"] == "Иванов"
