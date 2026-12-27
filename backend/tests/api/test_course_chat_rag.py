"""Чат М20 с ключом: RAG/поиск мокаются, живой HF не нужен."""

from __future__ import annotations

from unittest.mock import AsyncMock, MagicMock
from uuid import uuid4

import pytest
from fastapi import FastAPI
from httpx import AsyncClient

from core.config import settings
from domain.chatbot.ports import KnowledgeHit, PromptTemplate, WebHit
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
        self.kwargs = {}

    def reply(self, learner_text, *, course_title, course_context, history=None, **kwargs):
        del course_title, history
        self.kwargs = {"course_context": course_context, **kwargs}
        return LlmDraftResult(
            text=f"Ответ модели: {learner_text}",
            provider="openai",
            is_stub=False,
        )


class _FakeEmbedder:
    def embed(self, texts):
        return [[0.1, 0.2, 0.3] for _ in texts]


class _FakeKnowledge:
    async def search(self, embedding, *, top_k):
        del embedding, top_k
        return [
            KnowledgeHit(
                content="Инструктаж проводят до начала работ.",
                score=0.9,
                metadata={"title": "Памятка", "source": "hf:wikipedia-ru"},
            )
        ]


class _FakeWeb:
    def search(self, query, *, limit=5):
        del query, limit
        return [WebHit(title="Минтруд", url="https://example.test/mintrud", snippet="Разъяснение")]


class _FakePrompts:
    async def get_active(self, code):
        return PromptTemplate(code=code, system_prompt="Системный промпт ОТ", version="1")


class _FakeMemory:
    def __init__(self) -> None:
        self.saved = []

    async def recent_notes(self, **_kwargs):
        return []

    async def remember(self, **kwargs):
        self.saved.append(kwargs)


@pytest.mark.asyncio
async def test_public_chat_with_openai_stub_returns_steps_and_citations(
    client: AsyncClient, app: FastAPI, monkeypatch: pytest.MonkeyPatch
) -> None:
    course_id = uuid4()
    token = PublicShareTokenModel(
        token="ragtok",
        resource_type="chatbot_course",
        resource_id=course_id,
    )
    course = ChatbotCourseModel(
        id=course_id,
        organization_id=uuid4(),
        owner_user_id=uuid4(),
        title="Инструктаж",
        status="published",
        payload={"published_steps": [{"text": "Пройдите вводный инструктаж"}]},
    )
    session = AsyncMock()
    session.add = MagicMock()
    session.flush = AsyncMock()
    session.commit = AsyncMock()
    session.execute = AsyncMock(
        side_effect=[_scalar_result(token), _scalar_result(course), _scalar_result(None)]
    )
    fake_llm = _FakeLlm()
    monkeypatch.setattr(settings, "OPENAI_API_KEY", "sk-test")
    monkeypatch.setattr(settings, "WEB_SEARCH_ENABLED", True)
    monkeypatch.setattr(course_routers, "get_llm_client", lambda: fake_llm)
    monkeypatch.setattr(course_routers, "get_embedder", lambda: _FakeEmbedder())
    monkeypatch.setattr(
        course_routers, "SqlAlchemyKnowledgeSearch", lambda _session: _FakeKnowledge()
    )
    monkeypatch.setattr(course_routers, "get_web_search", lambda: _FakeWeb())
    monkeypatch.setattr(course_routers, "SqlAlchemyPromptStore", lambda _session: _FakePrompts())
    monkeypatch.setattr(course_routers, "SqlAlchemyMemoryStore", lambda _session: _FakeMemory())

    async def _session_override():
        yield session

    app.dependency_overrides[get_session] = _session_override
    try:
        response = await client.post(
            "/api/v1/public/courses/ragtok/messages",
            json={
                "learner_name": "Петров",
                "action": "chat",
                "text": "Какие бывают гарантии при сокращении штата?",
            },
        )
    finally:
        app.dependency_overrides.pop(get_session, None)

    assert response.status_code == 200
    body = response.json()
    assert body["is_stub"] is False
    assert [step["code"] for step in body["steps"]] == [
        "think",
        "retrieve_rag",
        "search_web",
        "generate",
    ]
    assert body["citations"]
    assert any(item["source"] == "web" for item in body["citations"])
    retrieve = next(step for step in body["steps"] if step["code"] == "retrieve_rag")
    assert retrieve["detail"] == "Найдено 1 фрагмент из Памятка"
    assert "Инструктаж проводят" not in retrieve["detail"]
    assert "Инструктаж проводят" in fake_llm.kwargs.get("rag_context", "")
    assert "example.test/mintrud" in fake_llm.kwargs.get("web_context", "")
    assert fake_llm.kwargs.get("system_prompt") == "Системный промпт ОТ"


class _LowScoreKnowledge:
    async def search(self, embedding, *, top_k):
        del embedding, top_k
        return [
            KnowledgeHit(
                content="Случайный энциклопедический абзац без темы курса.",
                score=0.11,
                metadata={"title": "Литва", "source": "hf:wikipedia-ru"},
            )
        ]


@pytest.mark.asyncio
async def test_public_chat_drops_rag_hits_below_score_threshold(
    client: AsyncClient, app: FastAPI, monkeypatch: pytest.MonkeyPatch
) -> None:
    course_id = uuid4()
    token = PublicShareTokenModel(
        token="raglowtok",
        resource_type="chatbot_course",
        resource_id=course_id,
    )
    course = ChatbotCourseModel(
        id=course_id,
        organization_id=uuid4(),
        owner_user_id=uuid4(),
        title="Инструктаж",
        status="published",
        payload={"published_steps": [{"text": "Пройдите вводный инструктаж"}]},
    )
    session = AsyncMock()
    session.add = MagicMock()
    session.flush = AsyncMock()
    session.commit = AsyncMock()
    session.execute = AsyncMock(
        side_effect=[_scalar_result(token), _scalar_result(course), _scalar_result(None)]
    )
    fake_llm = _FakeLlm()
    monkeypatch.setattr(settings, "OPENAI_API_KEY", "sk-test")
    monkeypatch.setattr(settings, "WEB_SEARCH_ENABLED", False)
    monkeypatch.setattr(settings, "RAG_MIN_SCORE", 0.32)
    monkeypatch.setattr(course_routers, "get_llm_client", lambda: fake_llm)
    monkeypatch.setattr(course_routers, "get_embedder", lambda: _FakeEmbedder())
    monkeypatch.setattr(
        course_routers, "SqlAlchemyKnowledgeSearch", lambda _session: _LowScoreKnowledge()
    )
    monkeypatch.setattr(course_routers, "get_web_search", lambda: _FakeWeb())
    monkeypatch.setattr(course_routers, "SqlAlchemyPromptStore", lambda _session: _FakePrompts())
    monkeypatch.setattr(course_routers, "SqlAlchemyMemoryStore", lambda _session: _FakeMemory())

    async def _session_override():
        yield session

    app.dependency_overrides[get_session] = _session_override
    try:
        response = await client.post(
            "/api/v1/public/courses/raglowtok/messages",
            json={
                "learner_name": "Петров",
                "action": "chat",
                "text": "Когда проводят вводный инструктаж?",
            },
        )
    finally:
        app.dependency_overrides.pop(get_session, None)

    assert response.status_code == 200
    body = response.json()
    retrieve = next(step for step in body["steps"] if step["code"] == "retrieve_rag")
    assert retrieve["status"] == "empty"
    assert retrieve["detail"] == "В базе знаний совпадений нет"
    assert "энциклопедический" not in fake_llm.kwargs.get("rag_context", "")
    assert body["citations"] == []
