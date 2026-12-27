"""OpenAI-совместимый Chat Completions для черновиков и учебного чата."""

from __future__ import annotations

import httpx

from common.exceptions.errors import ServiceUnavailableError
from infrastructure.llm.port import AbstractLlmClient, LlmDraftResult, LlmMessage

_UNAVAILABLE = "Не удалось получить ответ модели. Повторите запрос позже."
_DRAFT_SYSTEM = (
    "Ты методист по охране труда. Пишешь черновик урока на русском для специалиста. "
    "Черновик скрыт от работника до проверки. Не выдумывай номера законов, статьи и штрафы. "
    "Дай цель, три-четыре шага, проверочный вопрос и что закрепить. Несколько абзацев."
)
_REPLY_SYSTEM = (
    "Ты учебный помощник по курсу охраны труда. Отвечай по-русски, несколькими предложениями, "
    "только по опубликованному материалу курса. Если в материале нет ответа — так и скажи "
    "и предложи идти по шагам. Не упоминай скрытые черновики. Не выдумывай нормы и штрафы."
)


class OpenAiLlmClient(AbstractLlmClient):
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

    def draft(
        self,
        prompt: str,
        *,
        organization_id: str | None = None,
        course_title: str | None = None,
        course_context: str | None = None,
    ) -> LlmDraftResult:
        del organization_id
        user = f"Курс: {(course_title or '').strip() or 'без названия'}\nТема запроса: {prompt.strip()}"
        outline = (course_context or "").strip()
        if outline:
            user += f"\nУже заданные шаги курса:\n{outline[:3000]}"
        text = self._complete(
            [
                {"role": "system", "content": _DRAFT_SYSTEM},
                {"role": "user", "content": user},
            ]
        )
        return LlmDraftResult(text=text, provider="openai", is_stub=False)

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
        context_parts = [
            f"Курс: {course_title.strip() or 'курс'}",
            f"Опубликованный материал:\n{course_context.strip()[:6000]}",
        ]
        if rag_context.strip():
            context_parts.append(f"База знаний:\n{rag_context.strip()[:4000]}")
        if web_context.strip():
            context_parts.append(
                "Результаты веб-поиска (цитируй URL, не выдумывай):\n" + web_context.strip()[:4000]
            )
        if memory_context.strip():
            context_parts.append(f"Краткая память сессии:\n{memory_context.strip()[:1500]}")
        messages: list[dict[str, str]] = [
            {"role": "system", "content": (system_prompt or _REPLY_SYSTEM).strip()},
            {"role": "user", "content": "\n\n".join(context_parts)},
        ]
        for item in (history or [])[-8:]:
            if isinstance(item, dict):
                raw_role = str(item.get("role") or "user")
                text = str(item.get("text") or "").strip()
            else:
                raw_role = item.role
                text = item.text.strip()
            role = "assistant" if raw_role == "assistant" else "user"
            if text:
                messages.append({"role": role, "content": text[:2000]})
        prompt = learner_text.strip() or (
            "Кратко представь курс и первый шаг. Не задавай лишних вопросов."
        )
        messages.append({"role": "user", "content": prompt})
        text = self._complete(messages)
        return LlmDraftResult(text=text, provider="openai", is_stub=False)

    def _complete(self, messages: list[dict[str, str]]) -> str:
        url = f"{self._base_url}/chat/completions"
        try:
            with httpx.Client(timeout=self._timeout) as client:
                response = client.post(
                    url,
                    headers={"Authorization": f"Bearer {self._api_key}"},
                    json={"model": self._model, "messages": messages, "temperature": 0.4},
                )
                response.raise_for_status()
                data = response.json()
        except httpx.HTTPError as exc:
            raise ServiceUnavailableError(_UNAVAILABLE) from exc
        try:
            text = str(data["choices"][0]["message"]["content"] or "").strip()
        except (KeyError, IndexError, TypeError) as exc:
            raise ServiceUnavailableError(
                "Модель вернула непонятный ответ. Повторите запрос позже."
            ) from exc
        if not text:
            raise ServiceUnavailableError("Модель вернула пустой ответ. Повторите запрос позже.")
        return text
