"""API: M18–M21 публичные ручки, org/leads/auth."""

from __future__ import annotations

from datetime import UTC, datetime, timedelta
from unittest.mock import AsyncMock, MagicMock
from uuid import uuid4

import pytest
from fastapi import FastAPI
from httpx import AsyncClient

from core.config import settings
from domains.ot.infrastructure.models import (
    ChatbotCourseModel,
    ExamAttemptModel,
    ExamSessionModel,
    EquipmentUnitModel,
    ModuleDefinitionModel,
    OrganizationModel,
    PublicShareTokenModel,
    SubscriptionModel,
    TariffModuleAccessModel,
    TariffPlanModel,
)
from domains.users.infrastructure.manager import UserManager, get_user_manager
from infrastructure.captcha.verify import reset_captcha_store_for_tests
from infrastructure.postgres.session import get_session


def _scalar_result(value):
    r = MagicMock()
    r.scalar_one_or_none.return_value = value
    return r


def _rows_result(items):
    r = MagicMock()
    r.scalars.return_value.all.return_value = items
    r.scalars.return_value = items
    return r


@pytest.mark.asyncio
async def test_organization_get_patch(client: AsyncClient, app: FastAPI, sample_user_model) -> None:
    org_id = uuid4()
    org = OrganizationModel(
        id=org_id,
        owner_user_id=sample_user_model.id,
        name="Демо",
        status="active",
        details={"inn": "7700000000"},
    )
    session = AsyncMock()
    session.commit = AsyncMock()
    session.refresh = AsyncMock()

    async def _refresh(obj):
        return None

    session.refresh.side_effect = _refresh
    session.execute = AsyncMock(side_effect=[_scalar_result(org), _scalar_result(org)])

    async def _session_override():
        yield session

    app.dependency_overrides[get_session] = _session_override
    try:
        got = await client.get(f"/api/v1/organizations/{org_id}")
        assert got.status_code == 200
        assert got.json()["details"]["inn"] == "7700000000"
        patched = await client.patch(
            f"/api/v1/organizations/{org_id}",
            json={"name": "Новое имя", "status": "archived"},
        )
    finally:
        app.dependency_overrides.pop(get_session, None)

    assert patched.status_code == 200
    assert org.name == "Новое имя"
    assert org.status == "archived"


@pytest.mark.asyncio
async def test_plant3d_layers_catalog_on_extended_tariff(
    client: AsyncClient, app: FastAPI, sample_user_model
) -> None:
    org_id = uuid4()
    org = OrganizationModel(id=org_id, owner_user_id=sample_user_model.id, name="Org")
    sub = SubscriptionModel(user_id=sample_user_model.id, tariff_code="t20", status="active")
    plan = TariffPlanModel(id=uuid4(), code="t20", includes_extended_modules=True, org_limit=20)
    mod = ModuleDefinitionModel(id=uuid4(), code="M18")
    access = TariffModuleAccessModel(tariff_plan_id=plan.id, module_id=mod.id, enabled=True)
    session = AsyncMock()
    session.execute = AsyncMock(
        side_effect=[
            _scalar_result(org),
            _scalar_result(sub),
            _scalar_result(plan),
            _scalar_result(mod),
            _scalar_result(plan),
            _scalar_result(access),
        ]
    )

    async def _session_override():
        yield session

    app.dependency_overrides[get_session] = _session_override
    try:
        response = await client.get(f"/api/v1/orgs/{org_id}/plant3d/layers/catalog")
    finally:
        app.dependency_overrides.pop(get_session, None)

    assert response.status_code == 200
    assert len(response.json()["layers"]) >= 5


@pytest.mark.asyncio
async def test_public_exam_start_creates_attempt(client: AsyncClient, app: FastAPI) -> None:
    session_id = uuid4()
    org_id = uuid4()
    tok = PublicShareTokenModel(
        token="examtok",
        resource_type="exam_session",
        resource_id=session_id,
        expires_at=datetime.now(UTC).replace(tzinfo=None) + timedelta(days=1),
    )
    exam = ExamSessionModel(
        id=session_id,
        organization_id=org_id,
        owner_user_id=uuid4(),
        title="Тест Б",
        status="active",
        payload={},
    )
    session = AsyncMock()
    session.add = MagicMock()
    session.commit = AsyncMock()
    session.refresh = AsyncMock()
    session.execute = AsyncMock(side_effect=[_scalar_result(tok), _scalar_result(exam)])

    async def _session_override():
        yield session

    app.dependency_overrides[get_session] = _session_override
    try:
        response = await client.post(
            "/api/v1/public/exams/examtok/start",
            json={"learner_name": "Иванов"},
        )
    finally:
        app.dependency_overrides.pop(get_session, None)

    assert response.status_code == 201
    body = response.json()
    assert body["session_title"] == "Тест Б"
    assert body["bank_code"] == "demo_ot"
    assert len(body["questions"]) == 3
    assert "correct_option_id" not in response.text
    session.add.assert_called()


@pytest.mark.asyncio
async def test_public_exam_finish_scores_attempt(client: AsyncClient, app: FastAPI) -> None:
    session_id = uuid4()
    org_id = uuid4()
    attempt_id = uuid4()
    tok = PublicShareTokenModel(
        token="examtok",
        resource_type="exam_session",
        resource_id=session_id,
        expires_at=datetime.now(UTC).replace(tzinfo=None) + timedelta(days=1),
    )
    exam = ExamSessionModel(
        id=session_id,
        organization_id=org_id,
        owner_user_id=uuid4(),
        title="Тест Б",
        status="active",
        payload={"bank_code": "demo_ot"},
    )
    attempt = ExamAttemptModel(
        id=attempt_id,
        exam_session_id=session_id,
        organization_id=org_id,
        learner_name="Иванов",
        status="in_progress",
        payload={},
    )
    session = AsyncMock()
    session.commit = AsyncMock()
    session.execute = AsyncMock(
        side_effect=[_scalar_result(tok), _scalar_result(exam), _scalar_result(attempt)]
    )

    async def _session_override():
        yield session

    app.dependency_overrides[get_session] = _session_override
    try:
        response = await client.post(
            f"/api/v1/public/exams/examtok/attempts/{attempt_id}/finish",
            json={
                "answers": [
                    {"question_id": "q_fire_extinguisher", "option_id": "a"},
                    {"question_id": "q_ppe", "option_id": "b"},
                    {"question_id": "q_incident", "option_id": "a"},
                ]
            },
        )
    finally:
        app.dependency_overrides.pop(get_session, None)

    assert response.status_code == 200
    body = response.json()
    assert body["passed"] is False
    assert body["score"] == 2
    assert body["total"] == 3
    assert body["status"] == "completed"
    assert "correct_option_id" not in response.text
    assert attempt.status == "completed"


@pytest.mark.asyncio
async def test_public_course_dialog_next_step(client: AsyncClient, app: FastAPI) -> None:
    course_id = uuid4()
    tok = PublicShareTokenModel(
        token="coursetok",
        resource_type="chatbot_course",
        resource_id=course_id,
    )
    course = ChatbotCourseModel(
        id=course_id,
        organization_id=uuid4(),
        owner_user_id=uuid4(),
        title="Курс",
        status="published",
        payload={"published_steps": [{"text": "Шаг 1"}, {"text": "Шаг 2"}]},
    )
    session = AsyncMock()
    session.add = MagicMock()
    session.flush = AsyncMock()
    session.commit = AsyncMock()
    session.execute = AsyncMock(
        side_effect=[_scalar_result(tok), _scalar_result(course), _scalar_result(None)]
    )

    async def _session_override():
        yield session

    app.dependency_overrides[get_session] = _session_override
    try:
        response = await client.post(
            "/api/v1/public/courses/coursetok/messages",
            json={"learner_name": "Петров", "action": "next"},
        )
    finally:
        app.dependency_overrides.pop(get_session, None)

    assert response.status_code == 200
    assert "message" in response.json()


@pytest.mark.asyncio
async def test_equipment_public_resolve(client: AsyncClient, app: FastAPI) -> None:
    unit_id = uuid4()
    tok = PublicShareTokenModel(token="eqtok", resource_type="equipment_unit", resource_id=unit_id)
    unit = EquipmentUnitModel(
        id=unit_id,
        organization_id=uuid4(),
        owner_user_id=uuid4(),
        title="Насос",
        status="active",
        payload={"inventory_number": "EQ-1"},
    )
    session = AsyncMock()
    session.execute = AsyncMock(side_effect=[_scalar_result(tok), _scalar_result(unit)])

    async def _session_override():
        yield session

    app.dependency_overrides[get_session] = _session_override
    try:
        response = await client.get("/api/v1/public/equipment/eqtok")
    finally:
        app.dependency_overrides.pop(get_session, None)

    assert response.status_code == 200
    assert response.json()["public"]["inventory_number"] == "EQ-1"


@pytest.mark.asyncio
async def test_register_requires_consents_and_rejects_digits_password(
    client: AsyncClient,
) -> None:
    reset_captcha_store_for_tests()
    bad = await client.post(
        "/api/v1/auth/register",
        json={
            "email": "a@b.c",
            "password": "12345678",
            "username": "user1",
            "full_name": "Иван Иванов",
            "consents": [{"consent_type": "policy"}, {"consent_type": "offer"}],
        },
    )
    assert bad.status_code == 400
    missing = await client.post(
        "/api/v1/auth/register",
        json={
            "email": "a@b.c",
            "password": "Secret1!",
            "username": "user1",
            "full_name": "Иван Иванов",
            "consents": [{"consent_type": "policy"}],
        },
    )
    assert missing.status_code == 400


@pytest.mark.asyncio
async def test_register_normalizes_email_like_username(
    client: AsyncClient,
    app: FastAPI,
    sample_user_model,
) -> None:
    reset_captcha_store_for_tests()
    email = "regnorm-ot@example.com"
    expected_username = "regnorm_ot_example_com"

    session = AsyncMock()
    session.add = MagicMock()
    session.commit = AsyncMock()

    user_manager = AsyncMock(spec=UserManager)
    user_manager.users = MagicMock()
    user_manager.users.is_username_taken = AsyncMock(return_value=False)
    sample_user_model.email = email
    sample_user_model.username = expected_username
    user_manager.create = AsyncMock(return_value=sample_user_model)

    async def _session_override():
        yield session

    async def _manager_override():
        yield user_manager

    app.dependency_overrides[get_session] = _session_override
    app.dependency_overrides[get_user_manager] = _manager_override
    try:
        response = await client.post(
            "/api/v1/auth/register",
            json={
                "email": email,
                "password": "Secret1!",
                "username": email,
                "full_name": "Иван Иванов",
                "consents": [{"consent_type": "policy"}, {"consent_type": "offer"}],
            },
        )
    finally:
        app.dependency_overrides.pop(get_session, None)
        app.dependency_overrides.pop(get_user_manager, None)

    assert response.status_code == 201, response.text
    assert response.json()["email"] == email
    create_payload = user_manager.create.await_args.args[0]
    assert create_payload.username == expected_username


@pytest.mark.asyncio
async def test_special_tariff_lead_requires_policy(client: AsyncClient, app: FastAPI) -> None:
    session = AsyncMock()
    session.add = MagicMock()
    session.commit = AsyncMock()

    async def _session_override():
        yield session

    app.dependency_overrides[get_session] = _session_override
    try:
        response = await client.post(
            "/api/v1/public/leads/special-tariff",
            json={
                "contact_email": "x@y.z",
                "basis_type": "club",
                "policy_ack": False,
            },
        )
    finally:
        app.dependency_overrides.pop(get_session, None)

    assert response.status_code == 400
