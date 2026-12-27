"""Порты RAG, памяти, промптов и веб-поиска учебного чата."""

from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Any
from uuid import UUID


@dataclass(slots=True)
class KnowledgeHit:
    content: str
    score: float
    metadata: dict[str, Any] = field(default_factory=dict)


@dataclass(slots=True)
class WebHit:
    title: str
    url: str
    snippet: str


@dataclass(slots=True)
class AgentStep:
    code: str
    label: str
    status: str
    detail: str = ""


@dataclass(slots=True)
class PromptTemplate:
    code: str
    system_prompt: str
    version: str


class AbstractEmbedder(ABC):
    @abstractmethod
    def embed(self, texts: list[str]) -> list[list[float]]:
        """Векторы той же длины, что и texts. Пустой ключ — пустой список."""


class AbstractKnowledgeSearch(ABC):
    @abstractmethod
    async def search(self, embedding: list[float], *, top_k: int) -> list[KnowledgeHit]:
        """Ближайшие фрагменты базы знаний."""


class AbstractWebSearch(ABC):
    @abstractmethod
    def search(self, query: str, *, limit: int = 5) -> list[WebHit]:
        """Публичный поиск. Пустой список, если выключен или недоступен."""


class AbstractPromptStore(ABC):
    @abstractmethod
    async def get_active(self, code: str) -> PromptTemplate | None:
        """Активный системный промпт."""


class AbstractCourseLlm(ABC):
    @abstractmethod
    def reply(
        self,
        learner_text: str,
        *,
        course_title: str,
        course_context: str,
        history: list | None = None,
        system_prompt: str | None = None,
        rag_context: str = "",
        web_context: str = "",
        memory_context: str = "",
    ):
        """Ответ учебного чата."""


class AbstractMemoryStore(ABC):
    @abstractmethod
    async def recent_notes(
        self,
        *,
        organization_id: UUID | None,
        user_key: str,
        session_key: str,
        limit: int = 4,
    ) -> list[str]:
        """Краткие заметки сессии."""

    @abstractmethod
    async def remember(
        self,
        *,
        organization_id: UUID | None,
        user_key: str,
        session_key: str,
        content: str,
        metadata: dict[str, Any] | None = None,
    ) -> None:
        """Сохранить краткую заметку хода диалога."""
