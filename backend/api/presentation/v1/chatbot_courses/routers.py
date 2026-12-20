"""М20 — курсы чат-бота, публичный диалог, LLM-порт."""

from __future__ import annotations

import secrets
from datetime import UTC, datetime, timedelta
from uuid import UUID

from fastapi import APIRouter, Depends
from pydantic import BaseModel, Field
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from application.chatbot.dialog import extend_chat, learner_context, step_lines
from common.exceptions.errors import AppError, NotFoundError
from domains.ot.infrastructure.models import (
    ChatbotCourseModel,
    CourseDialogStateModel,
    PublicShareTokenModel,
)
from domains.ot.infrastructure.persistence.file_access import FileAccessService
from infrastructure.llm.factory import get_llm_client
from infrastructure.llm.port import LlmMessage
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
        history = [
            item for item in ((state.payload or {}).get("messages") or []) if isinstance(item, dict)
        ]
        learner_text = body.text.strip()
        reply_text = ""
        provider = None
        is_stub = None
        if learner_text or not history:
            result = get_llm_client().reply(
                learner_text,
                course_title=course.title or "",
                course_context=learner_context(course.payload),
                history=[
                    LlmMessage(
                        role=str(item.get("role") or "user"),
                        text=str(item.get("text") or ""),
                    )
                    for item in history
                    if str(item.get("text") or "").strip()
                ],
            )
            history = extend_chat(
                history,
                user_text=learner_text,
                assistant_text=result.text,
            )
            reply_text = result.text
            provider = result.provider
            is_stub = result.is_stub
        elif history:
            reply_text = str(history[-1].get("text") or "")
        payload = dict(state.payload or {})
        payload["messages"] = history
        state.payload = payload
        await session.commit()
        return {
            "step_index": state.step_index,
            "finished": payload.get("status") == "completed",
            "message": {"text": reply_text},
            "buttons": [],
            "messages": history,
            "reply": reply_text,
            "provider": provider,
            "is_stub": is_stub,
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
