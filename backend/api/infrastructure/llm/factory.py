from __future__ import annotations

from core.config import settings
from infrastructure.llm.openai_client import OpenAiLlmClient
from infrastructure.llm.port import AbstractLlmClient
from infrastructure.llm.stub_client import StubLlmClient

_client: AbstractLlmClient | None = None


def _api_key() -> str:
    return (settings.OPENAI_API_KEY or settings.LLM_API_KEY).strip()


def get_llm_client() -> AbstractLlmClient:
    global _client
    if _client is None:
        key = _api_key()
        if key:
            base_url = settings.OPENAI_BASE_URL.strip() or "https://api.openai.com/v1"
            model = settings.OPENAI_MODEL.strip() or "gpt-4o-mini"
            _client = OpenAiLlmClient(key, base_url=base_url, model=model)
        else:
            _client = StubLlmClient()
    return _client


def reset_llm_client_for_tests() -> None:
    global _client
    _client = None
