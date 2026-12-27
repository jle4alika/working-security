"""Порт генерации черновиков и ответов учебного чата (М20)."""

from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass


@dataclass(slots=True)
class LlmMessage:
    role: str
    text: str


@dataclass(slots=True)
class LlmDraftResult:
    text: str
    provider: str
    is_stub: bool


class AbstractLlmClient(ABC):
    @abstractmethod
    def draft(
        self,
        prompt: str,
        *,
        organization_id: str | None = None,
        course_title: str | None = None,
        course_context: str | None = None,
    ) -> LlmDraftResult:
        """Черновик урока для специалиста. Работнику не показывается."""

    @abstractmethod
    def reply(
        self,
        learner_text: str,
        *,
        course_title: str,
        course_context: str,
        history: list[LlmMessage] | None = None,
        system_prompt: str | None = None,
        rag_context: str = "",
        web_context: str = "",
        memory_context: str = "",
    ) -> LlmDraftResult:
        """Ответ работнику по курсу, RAG и найденным источникам."""
