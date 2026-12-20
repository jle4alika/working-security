"""Экспорт Word/Excel М03, М18–М21: краткая выгрузка в files."""

from __future__ import annotations

from unittest.mock import AsyncMock, MagicMock, patch
from uuid import uuid4

import pytest
from fastapi import FastAPI
from httpx import AsyncClient

from domains.ot.infrastructure.models import (
    ChatbotCourseModel,
    EquipmentUnitModel,
    ExamSessionModel,
    InstructionProjectModel,
    OrganizationModel,
    PlantSiteModel,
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
    "module_code,url_path,template_code,entity_factory,patch_path",
    [
        (
            "M03",
            "instructions/{id}/documents/excel",
            "instructions.instruction_xlsx",
            lambda org, uid, eid: InstructionProjectModel(
                id=eid,
                organization_id=org,
                owner_user_id=uid,
                title="Инструкция",
                status="draft",
                workflow_status="draft",
                payload={},
            ),
            "presentation.v1.instructions.routers.FileAccessService.save_rendered_document",
        ),
        (
            "M19",
            "exams/{id}/documents/word",
            "exams.session_word",
            lambda org, uid, eid: ExamSessionModel(
                id=eid,
                organization_id=org,
                owner_user_id=uid,
                title="Экзамен ОТ",
                status="active",
                payload={"question_bank": "demo_ot"},
            ),
            "presentation.v1.exams.routers.FileAccessService.save_rendered_document",
        ),
        (
            "M20",
            "chatbot_courses/{id}/documents/excel",
            "chatbot_courses.course_xlsx",
            lambda org, uid, eid: ChatbotCourseModel(
                id=eid,
                organization_id=org,
                owner_user_id=uid,
                title="Курс",
                status="active",
                payload={"steps": [{"text": "шаг 1"}]},
            ),
            "presentation.v1.chatbot_courses.routers.FileAccessService.save_rendered_document",
        ),
        (
            "M18",
            "plant3d/{id}/documents/word",
            "plant3d.site_word",
            lambda org, uid, eid: PlantSiteModel(
                id=eid,
                organization_id=org,
                owner_user_id=uid,
                title="Цех",
                status="active",
                payload={"enabled_layers": ["ppe", "risk"]},
            ),
            "presentation.v1.plant3d.routers.FileAccessService.save_rendered_document",
        ),
        (
            "M21",
            "equipment/{id}/documents/excel",
            "equipment.unit_xlsx",
            lambda org, uid, eid: EquipmentUnitModel(
                id=eid,
                organization_id=org,
                owner_user_id=uid,
                title="Кран",
                status="active",
                payload={"inventory_number": "EQ-1"},
            ),
            "presentation.v1.equipment.routers.FileAccessService.save_rendered_document",
        ),
    ],
)
async def test_module_brief_document_export(
    client: AsyncClient,
    app: FastAPI,
    sample_user_model,
    monkeypatch,
    module_code: str,
    url_path: str,
    template_code: str,
    entity_factory,
    patch_path: str,
) -> None:
    org_id = uuid4()
    entity_id = uuid4()
    org = OrganizationModel(id=org_id, owner_user_id=sample_user_model.id, name="Org")
    entity = entity_factory(org_id, sample_user_model.id, entity_id)
    file_id = uuid4()
    session = AsyncMock()
    session.execute = AsyncMock(side_effect=[_scalar_result(org), _scalar_result(entity)])
    session.commit = AsyncMock()
    captured: dict = {}

    async def _save_rendered_document(*_args, **kwargs):
        captured.update(kwargs)
        return _FileRef(file_id)

    monkeypatch.setattr(patch_path, _save_rendered_document)

    async def _session_override():
        yield session

    app.dependency_overrides[get_session] = _session_override
    path = f"/api/v1/orgs/{org_id}/" + url_path.format(id=entity_id)
    try:
        with patch.object(ModuleAccessService, "ensure_module", new=AsyncMock(return_value=None)):
            response = await client.post(path)
    finally:
        app.dependency_overrides.pop(get_session, None)

    assert response.status_code == 200
    body = response.json()
    assert body["template_code"] == template_code
    assert body["file_id"] == str(file_id)
    assert captured["template_code"] == template_code
    assert captured["organization_id"] == org_id
