"""Осмысленная заглушка LLM, если ключ модели не задан."""

from __future__ import annotations

import re

from core.config import settings
from infrastructure.llm.port import AbstractLlmClient, LlmDraftResult, LlmMessage

_WORD = re.compile(r"[а-яёa-z0-9]{4,}", re.IGNORECASE)


def _lines(context: str) -> list[str]:
    return [line.strip() for line in context.splitlines() if line.strip()]


def _tokens(text: str) -> set[str]:
    return {match.group(0).lower() for match in _WORD.finditer(text)}


def _line_matches(question: str, line: str) -> bool:
    folded = line.lower()
    for token in _tokens(question):
        if token in folded or token[:4] in folded:
            return True
    return False


class StubLlmClient(AbstractLlmClient):
    def draft(
        self,
        prompt: str,
        *,
        organization_id: str | None = None,
        course_title: str | None = None,
        course_context: str | None = None,
    ) -> LlmDraftResult:
        del organization_id
        title = (course_title or "").strip() or "курс по охране труда"
        topic = prompt.strip()
        parts = [
            f"Черновик урока для курса «{title}». Тема: {topic}.",
            "Текст видит только специалист. Работнику он попадёт после проверки и публикации.",
            "Цель: работник называет опасность, безопасный порядок действий и кому сообщить.",
            f"1. Вводная. Объясните, зачем тема «{topic}» нужна именно на этом рабочем месте.",
            "2. Типичная ошибка: продолжить работу «как обычно». Верный порядок — остановить работу, "
            "оградить зону и сообщить руководителю.",
            "3. Проверочный вопрос: что сделать первым, если риск уже проявился? "
            "Верный ответ — остановить работу и сообщить, а не ждать конца смены.",
            "4. Закрепление: попросите работника повторить три шага своими словами.",
        ]
        outline = (course_context or "").strip()
        if outline:
            parts.append("Не противоречьте уже заданным шагам курса:")
            parts.append(outline[:800])
        text = "\n".join(parts)
        if settings.LLM_STUB_MARK_RESPONSES:
            text = "[черновик-заглушка]\n" + text
        return LlmDraftResult(text=text, provider="stub", is_stub=True)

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
        del system_prompt, rag_context, web_context, memory_context
        title = course_title.strip() or "курс"
        lines = _lines(course_context)
        question = learner_text.strip()
        prior = len(history or [])
        if not question:
            parts = [
                f"Здравствуйте. Это учебный курс «{title}».",
                "Я отвечаю по опубликованным шагам. Скрытые черновики специалиста здесь не показываются.",
            ]
            if lines:
                parts.append("В курсе сейчас такое:")
                parts.extend(lines[:4])
            else:
                parts.append(
                    "Опубликованных шагов пока нет. Дождитесь, пока специалист откроет курс."
                )
            parts.append("Напишите вопрос своими словами или попросите разобрать первый шаг.")
            return LlmDraftResult(text="\n".join(parts), provider="stub", is_stub=True)

        hits = [line for line in lines if _line_matches(question, line)]
        parts = [
            f"По курсу «{title}» ответ опирается только на опубликованный материал.",
        ]
        if prior:
            parts.append("Учитываю уже сказанное в этом диалоге и не подменяю его общими фразами.")
        if hits:
            parts.append("Ближе всего к вашему вопросу такие шаги:")
            parts.extend(hits[:3])
            parts.append(
                "Если на площадке уже опасно, остановите работу и сообщите руководителю, "
                "а не продолжайте смену."
            )
        else:
            parts.append("В опубликованных шагах прямого ответа на этот вопрос нет.")
            if lines:
                parts.append("Курс разбирает другое:")
                parts.extend(lines[:3])
            parts.append("Уточните вопрос словами из темы курса или перейдите к следующему шагу.")
        return LlmDraftResult(text="\n".join(parts), provider="stub", is_stub=True)
