"""М19 — экзамены, публичный QR/токен."""

from __future__ import annotations

import secrets
from datetime import UTC, datetime, timedelta
from uuid import UUID

from fastapi import APIRouter, Depends
from pydantic import BaseModel, Field
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from common.exceptions.errors import AppError, NotFoundError
from domain.exams.scoring import public_questions, resolve_question_bank, score_answers
from domains.ot.infrastructure.models import (
    ExamAttemptModel,
    ExamSessionModel,
    PublicShareTokenModel,
)
from domains.ot.infrastructure.persistence.file_access import FileAccessService
from presentation.v1.dependencies.module_access import require_module
from presentation.v1.dependencies.org_access import OrgAccessContext, require_org_access
from infrastructure.postgres.session import get_session

router = APIRouter(tags=["exams"])


class PublicExamStartBody(BaseModel):
    learner_name: str = Field(min_length=1, max_length=255)
    employee_id: str | None = None


class PublicExamAnswer(BaseModel):
    question_id: str
    option_id: str


class PublicExamFinishBody(BaseModel):
    answers: list[PublicExamAnswer] = Field(min_length=1)


@router.post("/orgs/{org_id}/exams/{session_id}/public-link", status_code=201)
async def create_exam_public_link(
    org_id: UUID,
    session_id: UUID,
    session: AsyncSession = Depends(get_session),
    ctx: OrgAccessContext = Depends(require_org_access),
    __=Depends(require_module("M19")),
):
    r = await session.execute(
        select(ExamSessionModel).where(
            ExamSessionModel.id == session_id,
            ExamSessionModel.organization_id == org_id,
            ExamSessionModel.owner_user_id == ctx.user_id,
        )
    )
    exam_session = r.scalar_one_or_none()
    if not exam_session:
        raise NotFoundError("Сессия экзамена не найдена")
    token = secrets.token_urlsafe(24)
    expires = datetime.now(UTC).replace(tzinfo=None) + timedelta(days=30)
    session.add(
        PublicShareTokenModel(
            token=token,
            resource_type="exam_session",
            resource_id=session_id,
            expires_at=expires,
        )
    )
    await session.commit()
    return {
        "token": token,
        "public_path": f"/api/v1/public/exams/{token}/start",
        "expires_at": expires.isoformat() + "Z",
        "session_title": exam_session.title,
    }


@router.post("/public/exams/{token}/start", status_code=201)
async def public_exam_start(
    token: str,
    body: PublicExamStartBody,
    session: AsyncSession = Depends(get_session),
):
    r = await session.execute(
        select(PublicShareTokenModel).where(
            PublicShareTokenModel.token == token,
            PublicShareTokenModel.resource_type == "exam_session",
        )
    )
    tok = r.scalar_one_or_none()
    if not tok:
        raise NotFoundError("Экзамен не найден")
    if tok.expires_at and tok.expires_at < datetime.now(UTC).replace(tzinfo=None):
        raise NotFoundError("Ссылка на экзамен истекла")
    r2 = await session.execute(
        select(ExamSessionModel).where(ExamSessionModel.id == tok.resource_id)
    )
    exam_session = r2.scalar_one_or_none()
    if not exam_session:
        raise NotFoundError("Экзамен не найден")

    attempt = ExamAttemptModel(
        exam_session_id=exam_session.id,
        organization_id=exam_session.organization_id,
        learner_name=body.learner_name,
        status="in_progress",
        payload={
            "employee_id": body.employee_id,
            "started_at": datetime.now(UTC).replace(tzinfo=None).isoformat() + "Z",
            "answers": [],
        },
    )
    session.add(attempt)
    await session.commit()
    await session.refresh(attempt)
    bank = resolve_question_bank(exam_session.payload, exam_session.title)
    questions = public_questions(bank)
    if not questions:
        raise AppError("В экзамене нет вопросов")
    return {
        "attempt_id": str(attempt.id),
        "session_title": exam_session.title,
        "bank_title": str(bank.get("title") or "Банк вопросов"),
        "bank_code": str(bank.get("code") or ""),
        "questions": questions,
        "passing_percent": int(bank.get("passing_percent") or 70),
        "status": attempt.status,
    }


@router.post("/public/exams/{token}/attempts/{attempt_id}/finish")
async def public_exam_finish(
    token: str,
    attempt_id: UUID,
    body: PublicExamFinishBody,
    session: AsyncSession = Depends(get_session),
):
    r = await session.execute(
        select(PublicShareTokenModel).where(
            PublicShareTokenModel.token == token,
            PublicShareTokenModel.resource_type == "exam_session",
        )
    )
    tok = r.scalar_one_or_none()
    if not tok:
        raise NotFoundError("Экзамен не найден")
    if tok.expires_at and tok.expires_at < datetime.now(UTC).replace(tzinfo=None):
        raise NotFoundError("Ссылка на экзамен истекла")
    r2 = await session.execute(
        select(ExamSessionModel).where(ExamSessionModel.id == tok.resource_id)
    )
    exam_session = r2.scalar_one_or_none()
    if not exam_session:
        raise NotFoundError("Экзамен не найден")
    r3 = await session.execute(
        select(ExamAttemptModel).where(
            ExamAttemptModel.id == attempt_id,
            ExamAttemptModel.exam_session_id == exam_session.id,
        )
    )
    attempt = r3.scalar_one_or_none()
    if not attempt:
        raise NotFoundError("Попытка не найдена")
    if attempt.status == "completed":
        raise AppError("Попытка уже завершена")

    bank = resolve_question_bank(exam_session.payload, exam_session.title)
    try:
        score = score_answers(
            bank,
            [(answer.question_id, answer.option_id) for answer in body.answers],
        )
    except ValueError as exc:
        raise AppError(str(exc)) from exc
    finished_at = datetime.now(UTC).replace(tzinfo=None).isoformat() + "Z"
    attempt.status = "completed"
    attempt.payload = {
        **(attempt.payload or {}),
        "answers": [answer.model_dump() for answer in body.answers],
        "finished_at": finished_at,
        "result": score,
    }
    await session.commit()
    return {
        "attempt_id": str(attempt.id),
        "session_title": exam_session.title,
        "status": attempt.status,
        "score": score["score"],
        "total": score["total"],
        "percent": score["percent"],
        "passing_percent": score["passing_percent"],
        "passed": score["passed"],
        "finished_at": finished_at,
    }


async def _require_exam_session(
    session: AsyncSession,
    *,
    org_id: UUID,
    session_id: UUID,
    owner_user_id: UUID,
) -> ExamSessionModel:
    r = await session.execute(
        select(ExamSessionModel).where(
            ExamSessionModel.id == session_id,
            ExamSessionModel.organization_id == org_id,
            ExamSessionModel.owner_user_id == owner_user_id,
        )
    )
    row = r.scalar_one_or_none()
    if not row:
        raise NotFoundError("Сессия экзамена не найдена")
    return row


def _export_payload(org_id: UUID, template_code: str, file_ref) -> dict:
    return {
        "template_code": template_code,
        "file_id": str(file_ref.id),
        "size_bytes": file_ref.size_bytes,
        "mime_type": file_ref.mime_type,
        "download_path": f"/api/v1/orgs/{org_id}/files/{file_ref.id}",
    }


@router.post("/orgs/{org_id}/exams/{session_id}/documents/word")
async def exam_session_word(
    org_id: UUID,
    session_id: UUID,
    session: AsyncSession = Depends(get_session),
    ctx: OrgAccessContext = Depends(require_org_access),
    __=Depends(require_module("M19")),
):
    exam_session = await _require_exam_session(
        session, org_id=org_id, session_id=session_id, owner_user_id=ctx.user_id
    )
    template_code = "exams.session_word"
    context = {
        "title": f"Экзамен: {exam_session.title}",
        "organization_id": str(org_id),
        "resource_id": str(exam_session.id),
        "resource_title": exam_session.title,
        "status": exam_session.status,
        "detail": f"Банк вопросов: {(exam_session.payload or {}).get('question_bank', 'demo_ot')}",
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


@router.post("/orgs/{org_id}/exams/{session_id}/documents/excel")
async def exam_session_excel(
    org_id: UUID,
    session_id: UUID,
    session: AsyncSession = Depends(get_session),
    ctx: OrgAccessContext = Depends(require_org_access),
    __=Depends(require_module("M19")),
):
    exam_session = await _require_exam_session(
        session, org_id=org_id, session_id=session_id, owner_user_id=ctx.user_id
    )
    template_code = "exams.session_xlsx"
    context = {
        "title": f"Экзамен: {exam_session.title}",
        "organization_id": str(org_id),
        "resource_id": str(exam_session.id),
        "resource_title": exam_session.title,
        "status": exam_session.status,
        "detail": "Краткая выгрузка — не протокол комиссии",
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
