"""Без ключа учебный чат остаётся заглушкой и отвечает по тексту курса."""

from core.config import settings
from infrastructure.llm.factory import get_llm_client, reset_llm_client_for_tests
from infrastructure.llm.openai_client import OpenAiLlmClient
from infrastructure.llm.stub_client import StubLlmClient


def test_factory_uses_stub_without_key(monkeypatch) -> None:
    monkeypatch.setattr(settings, "OPENAI_API_KEY", "")
    monkeypatch.setattr(settings, "LLM_API_KEY", "")
    reset_llm_client_for_tests()
    try:
        assert isinstance(get_llm_client(), StubLlmClient)
    finally:
        reset_llm_client_for_tests()


def test_factory_uses_openai_when_key_present(monkeypatch) -> None:
    monkeypatch.setattr(settings, "OPENAI_API_KEY", "sk-test")
    monkeypatch.setattr(settings, "LLM_API_KEY", "")
    monkeypatch.setattr(settings, "OPENAI_BASE_URL", "https://example.test/v1")
    monkeypatch.setattr(settings, "OPENAI_MODEL", "test-model")
    reset_llm_client_for_tests()
    try:
        client = get_llm_client()
        assert isinstance(client, OpenAiLlmClient)
    finally:
        reset_llm_client_for_tests()


def test_stub_reply_uses_published_lines() -> None:
    client = StubLlmClient()
    result = client.reply(
        "что сделать при возгорании",
        course_title="Пожар",
        course_context="Остановите работу и сообщите руководителю\nДругой шаг про лестницу",
    )
    assert result.is_stub is True
    assert "Остановите работу" in result.text
    assert "Пожар" in result.text
