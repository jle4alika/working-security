"""Ход учебного чата: RAG, поиск, генерация и шаги для UI."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any
from uuid import UUID

from application.chatbot.dialog import extend_chat
from domain.chatbot.ports import (
    AbstractCourseLlm,
    AbstractEmbedder,
    AbstractKnowledgeSearch,
    AbstractMemoryStore,
    AbstractPromptStore,
    AbstractWebSearch,
    AgentStep,
    KnowledgeHit,
    WebHit,
)
from domain.chatbot.relevance import filter_hits_by_score

_STEP_LABELS = {
    "think": "Думает",
    "retrieve_rag": "Ищет в базе знаний",
    "search_web": "Ищет в интернете",
    "generate": "Готовит ответ",
}

_DEFAULT_PROMPT = (
    "Ты учебный помощник по курсу охраны труда. Отвечай по-русски. "
    "Цитируй только переданный контекст. Если ответа нет в контексте — так и скажи. "
    "Не выдумывай нормы. Это не юридическая консультация."
)


@dataclass(slots=True)
class CourseChatTurn:
    history: list[dict]
    reply: str
    provider: str | None
    is_stub: bool | None
    agent_status: str
    steps: list[dict[str, str]]
    citations: list[dict[str, Any]] = field(default_factory=list)


def _step(code: str, status: str, detail: str = "") -> AgentStep:
    return AgentStep(code=code, label=_STEP_LABELS[code], status=status, detail=detail)


def _steps_payload(steps: list[AgentStep]) -> list[dict[str, str]]:
    return [
        {"code": item.code, "label": item.label, "status": item.status, "detail": item.detail}
        for item in steps
    ]


def _course_covers(question: str, course_context: str) -> bool:
    tokens = {part for part in question.lower().split() if len(part) >= 4}
    if not tokens:
        return True
    folded = course_context.lower()
    hits = sum(1 for token in tokens if token in folded)
    return hits >= max(1, len(tokens) // 3)


def _format_rag(hits: list[KnowledgeHit]) -> str:
    lines: list[str] = []
    for index, hit in enumerate(hits, start=1):
        title = str(hit.metadata.get("title") or hit.metadata.get("source") or "фрагмент")
        lines.append(f"[{index}] {title}: {hit.content[:700]}")
    return "\n".join(lines)


def _format_web(hits: list[WebHit]) -> str:
    lines: list[str] = []
    for index, hit in enumerate(hits, start=1):
        lines.append(f"[{index}] {hit.title}\nURL: {hit.url}\n{hit.snippet}")
    return "\n".join(lines)


def _rag_step_detail(hits: list[KnowledgeHit]) -> str:
    titles: list[str] = []
    seen: set[str] = set()
    for hit in hits:
        title = str(hit.metadata.get("title") or hit.metadata.get("dataset_id") or "").strip()
        if not title or title in seen:
            continue
        seen.add(title)
        titles.append(title[:80])
        if len(titles) >= 3:
            break
    if not hits:
        return "В базе знаний совпадений нет"
    suffix = f" из {', '.join(titles)}" if titles else ""
    count = len(hits)
    if count % 10 == 1 and count % 100 != 11:
        noun = "фрагмент"
    elif 2 <= count % 10 <= 4 and not 12 <= count % 100 <= 14:
        noun = "фрагмента"
    else:
        noun = "фрагментов"
    return f"Найдено {count} {noun}{suffix}"


def _citations(rag: list[KnowledgeHit], web: list[WebHit]) -> list[dict[str, Any]]:
    items: list[dict[str, Any]] = []
    for hit in rag:
        items.append(
            {
                "source": "rag",
                "title": str(
                    hit.metadata.get("title") or hit.metadata.get("source") or "База знаний"
                ),
                "url": str(hit.metadata.get("url") or ""),
                "snippet": hit.content[:280],
            }
        )
    for hit in web:
        items.append(
            {
                "source": "web",
                "title": hit.title,
                "url": hit.url,
                "snippet": hit.snippet,
            }
        )
    return items


async def run_course_chat_turn(
    *,
    learner_text: str,
    course_title: str,
    course_context: str,
    history: list[dict],
    llm: AbstractCourseLlm,
    embedder: AbstractEmbedder,
    knowledge: AbstractKnowledgeSearch,
    web_search: AbstractWebSearch,
    prompts: AbstractPromptStore,
    memory: AbstractMemoryStore,
    organization_id: UUID | None,
    user_key: str,
    session_key: str,
    prompt_code: str,
    rag_top_k: int,
    web_enabled: bool,
    openai_enabled: bool,
    rag_min_score: float = 0.32,
) -> CourseChatTurn:
    steps = [_step("think", "done", "Разбираю вопрос и опубликованный курс")]
    prior = [
        {"role": str(item.get("role") or "user"), "text": str(item.get("text") or "")}
        for item in history
        if str(item.get("text") or "").strip()
    ]
    question = learner_text.strip()
    if not question and history:
        last = str(history[-1].get("text") or "")
        steps.append(_step("retrieve_rag", "skipped", "Повтор последнего ответа"))
        steps.append(_step("search_web", "skipped", "Поиск не нужен"))
        steps.append(_step("generate", "skipped", "Нового вопроса нет"))
        return CourseChatTurn(
            history=history,
            reply=last,
            provider=None,
            is_stub=None,
            agent_status="done",
            steps=_steps_payload(steps),
        )

    rag_hits: list[KnowledgeHit] = []
    if openai_enabled and question:
        try:
            vectors = embedder.embed([question])
            if vectors:
                rag_hits = await knowledge.search(vectors[0], top_k=rag_top_k)
                rag_hits = filter_hits_by_score(rag_hits, min_score=rag_min_score)
        except Exception:
            rag_hits = []
        steps.append(
            _step(
                "retrieve_rag",
                "done" if rag_hits else "empty",
                _rag_step_detail(rag_hits),
            )
        )
    else:
        steps.append(
            _step(
                "retrieve_rag",
                "skipped",
                "Без OPENAI_API_KEY поиск по embeddings не выполняется",
            )
        )

    web_hits: list[WebHit] = []
    need_web = bool(
        web_enabled and openai_enabled and question and not _course_covers(question, course_context)
    )
    if need_web:
        web_hits = web_search.search(question, limit=5)
        steps.append(
            _step(
                "search_web",
                "done" if web_hits else "empty",
                f"Найдено ссылок: {len(web_hits)}" if web_hits else "Поиск ничего не вернул",
            )
        )
    else:
        reason = "Вопрос покрыт курсом" if question else "Поиск не нужен"
        if not web_enabled:
            reason = "Веб-поиск выключен"
        elif not openai_enabled:
            reason = "Без ключа модели поиск не вызывается"
        steps.append(_step("search_web", "skipped", reason))

    prompt = await prompts.get_active(prompt_code)
    notes = await memory.recent_notes(
        organization_id=organization_id,
        user_key=user_key,
        session_key=session_key,
    )
    result = llm.reply(
        question,
        course_title=course_title,
        course_context=course_context,
        history=prior,
        system_prompt=(prompt.system_prompt if prompt else _DEFAULT_PROMPT),
        rag_context=_format_rag(rag_hits),
        web_context=_format_web(web_hits),
        memory_context="\n".join(notes),
    )
    steps.append(_step("generate", "done", "Ответ собран"))
    new_history = extend_chat(history, user_text=question, assistant_text=result.text)
    if question:
        summary = f"Вопрос: {question[:240]}\nОтвет: {result.text[:240]}"
        await memory.remember(
            organization_id=organization_id,
            user_key=user_key,
            session_key=session_key,
            content=summary,
            metadata={"course_title": course_title},
        )
    status = "stub" if result.is_stub else "done"
    return CourseChatTurn(
        history=new_history,
        reply=result.text,
        provider=result.provider,
        is_stub=result.is_stub,
        agent_status=status,
        steps=_steps_payload(steps),
        citations=_citations(rag_hits, web_hits),
    )
