"""Публичный чат курса: история и скрытые черновики."""

from __future__ import annotations

from unittest.mock import AsyncMock, MagicMock
from uuid import uuid4

import pytest
from fastapi import FastAPI
from httpx import AsyncClient

from domains.ot.infrastructure.models import ChatbotCourseModel, PublicShareTokenModel
from infrastructure.llm.port import LlmDraftResult
from infrastructure.postgres.session import get_session
from presentation.v1.chatbot_courses import routers as course_routers


def _scalar_result(value):
    result = MagicMock()
    result.scalar_one_or_none.return_value = value
    return result


class _FakeLlm:
    def __init__(self) -> None:
        self.context = ""

    def reply(self, learner_text, *, course_title, course_context, history=None, **_kwargs):
        del course_title, history
        self.context = course_context
        return LlmDraftResult(
            text=f"Ответ по курсу: {learner_text}",
            provider="stub",
            is_stub=True,
        )


@pytest.mark.asyncio
async def test_public_course_chat_hides_drafts_and_keeps_history(
    client: AsyncClient, app: FastAPI, monkeypatch: pytest.MonkeyPatch
) -> None:
    course_id = uuid4()
    token = PublicShareTokenModel(
        token="coursetok",
        resource_type="chatbot_course",
        resource_id=course_id,
    )
    course = ChatbotCourseModel(
        id=course_id,
        organization_id=uuid4(),
        owner_user_id=uuid4(),
        title="Огнетушитель",
        status="published",
        payload={
            "published_steps": [{"text": "Остановите работу и сообщите руководителю"}],
            "steps": [{"text": "СКРЫТЫЙ-ШАГ-ЧЕРНОВИКА"}],
            "ai_drafts": [{"text": "СКРЫТЫЙ-ЧЕРНОВИК-991"}],
        },
    )
    session = AsyncMock()
    session.add = MagicMock()
    session.flush = AsyncMock()
    session.commit = AsyncMock()
    session.execute = AsyncMock(
        side_effect=[_scalar_result(token), _scalar_result(course), _scalar_result(None)]
    )
    fake = _FakeLlm()
    monkeypatch.setattr(course_routers, "get_llm_client", lambda: fake)

    async def _session_override():
        yield session

    app.dependency_overrides[get_session] = _session_override
    try:
        response = await client.post(
            "/api/v1/public/courses/coursetok/messages",
            json={"learner_name": "Петров", "action": "chat", "text": "Что делать при пожаре?"},
        )
    finally:
        app.dependency_overrides.pop(get_session, None)

    assert response.status_code == 200
    body = response.json()
    assert [item["role"] for item in body["messages"]] == ["user", "assistant"]
    assert body["messages"][0]["text"] == "Что делать при пожаре?"
    assert "Остановите работу" in fake.context
    assert "СКРЫТЫЙ-ЧЕРНОВИК-991" not in fake.context
    assert "СКРЫТЫЙ-ШАГ-ЧЕРНОВИКА" not in fake.context
    assert "СКРЫТЫЙ" not in response.text
    assert body["agent_status"] == "stub"
    assert [step["code"] for step in body["steps"]] == [
        "think",
        "retrieve_rag",
        "search_web",
        "generate",
    ]
