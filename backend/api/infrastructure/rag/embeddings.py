"""OpenAI embeddings. Без ключа векторы не считаются."""

from __future__ import annotations

import hashlib
import math

import httpx

from common.exceptions.errors import ServiceUnavailableError
from core.config import settings
from domain.chatbot.ports import AbstractEmbedder

_UNAVAILABLE = "Не удалось получить embeddings. Повторите запрос позже."


class OpenAiEmbedder(AbstractEmbedder):
    def __init__(
        self,
        api_key: str,
        *,
        base_url: str,
        model: str,
        timeout: float = 30.0,
    ) -> None:
        self._api_key = api_key
        self._base_url = base_url.rstrip("/")
        self._model = model
        self._timeout = timeout

    def embed(self, texts: list[str]) -> list[list[float]]:
        cleaned = [item.strip() for item in texts if item and item.strip()]
        if not cleaned:
            return []
        url = f"{self._base_url}/embeddings"
        try:
            with httpx.Client(timeout=self._timeout) as client:
                response = client.post(
                    url,
                    headers={"Authorization": f"Bearer {self._api_key}"},
                    json={"model": self._model, "input": cleaned},
                )
                response.raise_for_status()
                data = response.json()
        except httpx.HTTPError as exc:
            raise ServiceUnavailableError(_UNAVAILABLE) from exc
        try:
            rows = sorted(data["data"], key=lambda item: int(item["index"]))
            return [list(map(float, item["embedding"])) for item in rows]
        except (KeyError, TypeError, ValueError) as exc:
            raise ServiceUnavailableError("Сервис embeddings вернул непонятный ответ.") from exc


class StubEmbedder(AbstractEmbedder):
    """Детерминированный вектор для тестов и режима без ключа."""

    def __init__(self, dim: int = 1536) -> None:
        self._dim = dim

    def embed(self, texts: list[str]) -> list[list[float]]:
        vectors: list[list[float]] = []
        for text in texts:
            digest = hashlib.sha256(text.encode("utf-8")).digest()
            raw = [(digest[i % len(digest)] / 255.0) * 2 - 1 for i in range(self._dim)]
            norm = math.sqrt(sum(value * value for value in raw)) or 1.0
            vectors.append([value / norm for value in raw])
        return vectors


def get_embedder() -> AbstractEmbedder:
    key = (settings.OPENAI_API_KEY or settings.LLM_API_KEY).strip()
    if not key:
        return StubEmbedder(settings.OPENAI_EMBEDDING_DIM)
    base_url = settings.OPENAI_BASE_URL.strip() or "https://api.openai.com/v1"
    model = settings.OPENAI_EMBEDDING_MODEL.strip() or "text-embedding-3-small"
    return OpenAiEmbedder(key, base_url=base_url, model=model)
