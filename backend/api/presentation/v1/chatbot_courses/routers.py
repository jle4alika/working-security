"""М20 — курсы чат-бота, публичный диалог, LLM-порт."""

from __future__ import annotations

import secrets
from datetime import UTC, datetime, timedelta
from uuid import UUID

from fastapi import APIRouter, Depends
from pydantic import BaseModel, Field
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from application.chatbot.agent import run_course_chat_turn
from application.chatbot.dialog import learner_context, step_lines
from common.exceptions.errors import AppError, NotFoundError
from core.config import settings
from domains.ot.infrastructure.models import (
    ChatbotCourseModel,
    CourseDialogStateModel,
    PublicShareTokenModel,
)
from domains.ot.infrastructure.persistence.agent_rag_store import (
    SqlAlchemyKnowledgeSearch,
    SqlAlchemyMemoryStore,
    SqlAlchemyPromptStore,
)
from domains.ot.infrastructure.persistence.file_access import FileAccessService
from infrastructure.llm.factory import get_llm_client
from infrastructure.rag.embeddings import get_embedder
from infrastructure.rag.web_search import get_web_search
from presentation.v1.dependencies.module_access import require_module
from presentation.v1.dependencies.org_access import OrgAccessContext, require_org_access
from infrastructure.postgres.session import get_session

router = APIRouter(tags=["chatbot_courses"])


class AiDraftBody(BaseModel):
    prompt: str = Field(min_length=1, max_length=4000)


class PublishCourseBody(BaseModel):
    steps: list[dict] = Field(default_factory=list)


class PublicCourseMessageBody(BaseModel):
    learner_name: str = Field(default="", max_length=255)
    action: str = Field(default="next")
    answer_key: str | None = None
    text: str = Field(default="", max_length=2000)


def _course_steps(course: ChatbotCourseModel) -> list[dict]:
    published = (course.payload or {}).get("published_steps")
    if isinstance(published, list) and published:
        return published
    draft = (course.payload or {}).get("steps")
    return draft if isinstance(draft, list) else []


def _openai_enabled() -> bool:
    return bool((settings.OPENAI_API_KEY or settings.LLM_API_KEY).strip())


async def _chat_turn(
    session: AsyncSession,
    *,
    course: ChatbotCourseModel,
    state: CourseDialogStateModel,
    learner_text: str,
    user_key: str,
    session_key: str,
    course_context: str,
):
    history = [
        item for item in ((state.payload or {}).get("messages") or []) if isinstance(item, dict)
    ]
    if not learner_text.strip() and history:
        last = str(history[-1].get("text") or "")
        return {
            "history": history,
            "reply": last,
            "provider": None,
            "is_stub": None,
            "agent_status": "done",
            "steps": [],
            "citations": [],
        }
    turn = await run_course_chat_turn(
        learner_text=learner_text,
        course_title=course.title or "",
        course_context=course_context,
        history=history,
        llm=get_llm_client(),
        embedder=get_embedder(),
        knowledge=SqlAlchemyKnowledgeSearch(session),
        web_search=get_web_search(),
        prompts=SqlAlchemyPromptStore(session),
        memory=SqlAlchemyMemoryStore(session),
        organization_id=course.organization_id,
        user_key=user_key,
        session_key=session_key,
        prompt_code=settings.AGENT_PROMPT_CODE,
        rag_top_k=settings.RAG_TOP_K,
        rag_min_score=settings.RAG_MIN_SCORE,
        web_enabled=settings.WEB_SEARCH_ENABLED,
        openai_enabled=_openai_enabled(),
    )
    payload = dict(state.payload or {})
    payload["messages"] = turn.history
    state.payload = payload
    return {
        "history": turn.history,
        "reply": turn.reply,
        "provider": turn.provider,
        "is_stub": turn.is_stub,
        "agent_status": turn.agent_status,
        "steps": turn.steps,
        "citations": turn.citations,
    }


@router.post("/orgs/{org_id}/chatbot_courses/{course_id}/ai-draft")
async def chatbot_ai_draft(
    org_id: UUID,
    course_id: UUID,
    body: AiDraftBody,
    session: AsyncSession = Depends(get_session),
    ctx: OrgAccessContext = Depends(require_org_access),
    __=Depends(require_module("M20")),
):
    r = await session.execute(
        select(ChatbotCourseModel).where(
            ChatbotCourseModel.id == course_id,
            ChatbotCourseModel.organization_id == org_id,
            ChatbotCourseModel.owner_user_id == ctx.user_id,
        )
    )
    course = r.scalar_one_or_none()
    if not course:
        raise NotFoundError("Курс не найден")
    client = get_llm_client()
    draft = client.draft(
        body.prompt,
        organization_id=str(org_id),
        course_title=course.title,
        course_context=step_lines(_course_steps(course)),
    )
    payload = dict(course.payload or {})
    drafts = list(payload.get("ai_drafts") or [])
    drafts.append(
        {
            "text": draft.text,
            "provider": draft.provider,
            "is_stub": draft.is_stub,
            "approved": False,
        }
    )
    payload["ai_drafts"] = drafts[-10:]
    course.payload = payload
    await session.commit()
    return {
        "draft": draft.text,
        "provider": draft.provider,
        "is_stub": draft.is_stub,
        "requires_approval": True,
    }


@router.post("/orgs/{org_id}/chatbot_courses/{course_id}/publish")
async def chatbot_publish(
    org_id: UUID,
    course_id: UUID,
    body: PublishCourseBody,
    session: AsyncSession = Depends(get_session),
    ctx: OrgAccessContext = Depends(require_org_access),
    __=Depends(require_module("M20")),
):
    r = await session.execute(
        select(ChatbotCourseModel).where(
            ChatbotCourseModel.id == course_id,
            ChatbotCourseModel.organization_id == org_id,
            ChatbotCourseModel.owner_user_id == ctx.user_id,
        )
    )
    course = r.scalar_one_or_none()
    if not course:
        raise NotFoundError("Курс не найден")
    if not body.steps:
        raise AppError("Нельзя опубликовать курс без шагов")
    payload = dict(course.payload or {})
    payload["published_steps"] = body.steps
    payload["published_at"] = datetime.now(UTC).replace(tzinfo=None).isoformat() + "Z"
    course.payload = payload
    course.status = "published"
    await session.commit()
    return {"id": str(course.id), "status": course.status, "steps_count": len(body.steps)}


@router.post("/orgs/{org_id}/chatbot_courses/{course_id}/public-link", status_code=201)
async def chatbot_public_link(
    org_id: UUID,
    course_id: UUID,
    session: AsyncSession = Depends(get_session),
    ctx: OrgAccessContext = Depends(require_org_access),
    __=Depends(require_module("M20")),
):
    r = await session.execute(
        select(ChatbotCourseModel).where(
            ChatbotCourseModel.id == course_id,
            ChatbotCourseModel.organization_id == org_id,
            ChatbotCourseModel.owner_user_id == ctx.user_id,
        )
    )
    course = r.scalar_one_or_none()
    if not course:
        raise NotFoundError("Курс не найден")
    if course.status != "published":
        raise AppError("Сначала опубликуйте курс")
    token = secrets.token_urlsafe(24)
    expires = datetime.now(UTC).replace(tzinfo=None) + timedelta(days=90)
    session.add(
        PublicShareTokenModel(
            token=token,
            resource_type="chatbot_course",
            resource_id=course_id,
            expires_at=expires,
        )
    )
    await session.commit()
    return {
        "token": token,
        "messages_path": f"/api/v1/public/courses/{token}/messages",
        "expires_at": expires.isoformat() + "Z",
    }


@router.post("/public/courses/{token}/messages")
async def public_course_messages(
    token: str,
    body: PublicCourseMessageBody,
    session: AsyncSession = Depends(get_session),
):
    r = await session.execute(
        select(PublicShareTokenModel).where(
            PublicShareTokenModel.token == token,
            PublicShareTokenModel.resource_type == "chatbot_course",
        )
    )
    tok = r.scalar_one_or_none()
    if not tok:
        raise NotFoundError("Курс не найден")
    if tok.expires_at and tok.expires_at < datetime.now(UTC).replace(tzinfo=None):
        raise NotFoundError("Ссылка на курс истекла")
    r2 = await session.execute(
        select(ChatbotCourseModel).where(ChatbotCourseModel.id == tok.resource_id)
    )
    course = r2.scalar_one_or_none()
    if not course:
        raise NotFoundError("Курс не найден")
    steps = _course_steps(course)
    if not steps:
        raise AppError("Курс не содержит шагов")

    learner_name = body.learner_name.strip()
    state_q = await session.execute(
        select(CourseDialogStateModel).where(
            CourseDialogStateModel.share_token == token,
            CourseDialogStateModel.learner_name == learner_name,
        )
    )
    state = state_q.scalar_one_or_none()
    if not state:
        state = CourseDialogStateModel(
            course_id=course.id,
            organization_id=course.organization_id,
            share_token=token,
            learner_name=learner_name,
            step_index=0,
            payload={},
        )
        session.add(state)
        await session.flush()

    if body.action == "chat":
        turn = await _chat_turn(
            session,
            course=course,
            state=state,
            learner_text=body.text.strip(),
            user_key=learner_name or "anonymous",
            session_key=f"public:{token}:{learner_name}",
            course_context=learner_context(course.payload),
        )
        await session.commit()
        payload = dict(state.payload or {})
        return {
            "step_index": state.step_index,
            "finished": payload.get("status") == "completed",
            "message": {"text": turn["reply"]},
            "buttons": [],
            "messages": turn["history"],
            "reply": turn["reply"],
            "provider": turn["provider"],
            "is_stub": turn["is_stub"],
            "agent_status": turn["agent_status"],
            "steps": turn["steps"],
            "citations": turn["citations"],
        }

    if body.action == "restart":
        state.step_index = 0
        state.payload = {}
    elif body.action == "next" and state.step_index < len(steps) - 1:
        state.step_index += 1

    current = steps[min(state.step_index, len(steps) - 1)]
    finished = state.step_index >= len(steps) - 1 and body.action == "next"
    if finished:
        state.payload = {
            **(state.payload or {}),
            "completed_at": datetime.now(UTC).isoformat(),
            "status": "completed",
        }

    await session.commit()
    stored_messages = (state.payload or {}).get("messages") or []
    return {
        "step_index": state.step_index,
        "finished": finished,
        "message": current,
        "buttons": current.get("buttons") or [],
        "messages": stored_messages if isinstance(stored_messages, list) else [],
        "reply": "",
        "provider": None,
        "is_stub": None,
        "agent_status": None,
        "steps": [],
        "citations": [],
    }


@router.post("/orgs/{org_id}/chatbot_courses/{course_id}/messages")
async def cabinet_course_messages(
    org_id: UUID,
    course_id: UUID,
    body: PublicCourseMessageBody,
    session: AsyncSession = Depends(get_session),
    ctx: OrgAccessContext = Depends(require_org_access),
    __=Depends(require_module("M20")),
):
    course = await _require_course(
        session, org_id=org_id, course_id=course_id, owner_user_id=ctx.user_id
    )
    session_key = f"cabinet:{course_id}:{ctx.user_id}"
    share_token = f"cab:{course_id}"
    state_q = await session.execute(
        select(CourseDialogStateModel).where(
            CourseDialogStateModel.course_id == course.id,
            CourseDialogStateModel.share_token == share_token,
            CourseDialogStateModel.learner_name == str(ctx.user_id),
        )
    )
    state = state_q.scalar_one_or_none()
    if not state:
        state = CourseDialogStateModel(
            course_id=course.id,
            organization_id=course.organization_id,
            share_token=share_token,
            learner_name=str(ctx.user_id),
            step_index=0,
            payload={},
        )
        session.add(state)
        await session.flush()
    context = learner_context(course.payload) or step_lines(_course_steps(course))
    turn = await _chat_turn(
        session,
        course=course,
        state=state,
        learner_text=body.text.strip(),
        user_key=str(ctx.user_id),
        session_key=session_key,
        course_context=context,
    )
    await session.commit()
    return {
        "messages": turn["history"],
        "reply": turn["reply"],
        "provider": turn["provider"],
        "is_stub": turn["is_stub"],
        "agent_status": turn["agent_status"],
        "steps": turn["steps"],
        "citations": turn["citations"],
    }


async def _require_course(
    session: AsyncSession,
    *,
    org_id: UUID,
    course_id: UUID,
    owner_user_id: UUID,
) -> ChatbotCourseModel:
    r = await session.execute(
        select(ChatbotCourseModel).where(
            ChatbotCourseModel.id == course_id,
            ChatbotCourseModel.organization_id == org_id,
            ChatbotCourseModel.owner_user_id == owner_user_id,
        )
    )
    row = r.scalar_one_or_none()
    if not row:
        raise NotFoundError("Курс не найден")
    return row


def _export_payload(org_id: UUID, template_code: str, file_ref) -> dict:
    return {
        "template_code": template_code,
        "file_id": str(file_ref.id),
        "size_bytes": file_ref.size_bytes,
        "mime_type": file_ref.mime_type,
        "download_path": f"/api/v1/orgs/{org_id}/files/{file_ref.id}",
    }


@router.post("/orgs/{org_id}/chatbot_courses/{course_id}/documents/word")
async def chatbot_course_word(
    org_id: UUID,
    course_id: UUID,
    session: AsyncSession = Depends(get_session),
    ctx: OrgAccessContext = Depends(require_org_access),
    __=Depends(require_module("M20")),
):
    course = await _require_course(
        session, org_id=org_id, course_id=course_id, owner_user_id=ctx.user_id
    )
    steps = _course_steps(course)
    template_code = "chatbot_courses.course_word"
    context = {
        "title": f"Курс: {course.title}",
        "organization_id": str(org_id),
        "resource_id": str(course.id),
        "resource_title": course.title,
        "status": course.status,
        "detail": f"Шагов в сценарии: {len(steps)}",
    }
    file_ref = await FileAccessService().save_rendered_document(
        session,
        template_code=template_code,
        owner_user_id=ctx.user_id,
        organization_id=org_id,
        context=context,
    )
    await session.commit()
    return _export_payload(org_id, template_code, file_ref)


@router.post("/orgs/{org_id}/chatbot_courses/{course_id}/documents/excel")
async def chatbot_course_excel(
    org_id: UUID,
    course_id: UUID,
    session: AsyncSession = Depends(get_session),
    ctx: OrgAccessContext = Depends(require_org_access),
    __=Depends(require_module("M20")),
):
    course = await _require_course(
        session, org_id=org_id, course_id=course_id, owner_user_id=ctx.user_id
    )
    template_code = "chatbot_courses.course_xlsx"
    context = {
        "title": f"Курс: {course.title}",
        "organization_id": str(org_id),
        "resource_id": str(course.id),
        "resource_title": course.title,
        "status": course.status,
        "detail": "Краткая выгрузка сценария",
    }
    file_ref = await FileAccessService().save_rendered_document(
        session,
        template_code=template_code,
        owner_user_id=ctx.user_id,
        organization_id=org_id,
        context=context,
    )
    await session.commit()
    return _export_payload(org_id, template_code, file_ref)
