"""Расширенная регистрация: профиль, согласия, captcha (docs `03`)."""

from __future__ import annotations

import uuid
from datetime import UTC, datetime

from fastapi import APIRouter, Depends, Request
from fastapi_users import exceptions as fu_exceptions
from pydantic import BaseModel, EmailStr, Field
from sqlalchemy.ext.asyncio import AsyncSession

from common.exceptions.errors import AppError
from core.config import settings
from domains.ot.infrastructure.models import ConsentRecordModel, UserProfileModel
from domains.users.domain.entities import User
from domains.users.domain.errors import InvalidPasswordError, InvalidUsernameError
from domains.users.infrastructure.auth_schemas import UserRead
from domains.users.infrastructure.manager import UserManager, get_user_manager
from infrastructure.captcha.verify import require_valid_captcha
from infrastructure.postgres.session import get_session

router = APIRouter(tags=["auth"])


class ConsentEntry(BaseModel):
    consent_type: str = Field(min_length=1, max_length=64)
    document_version_id: uuid.UUID | None = None


class RegisterBody(BaseModel):
    email: EmailStr
    password: str = Field(min_length=8)
    username: str = Field(default="", max_length=64)
    full_name: str = Field(min_length=1, max_length=255)
    job_title: str = Field(default="", max_length=255)
    birth_day: int | None = Field(default=None, ge=1, le=31)
    birth_month: int | None = Field(default=None, ge=1, le=12)
    consents: list[ConsentEntry] = Field(default_factory=list)
    captcha_token: str = Field(default="")


async def _unique_username(user_manager: UserManager, email: str, preferred: str) -> str:
    try:
        base = User.normalize_username(email, preferred)
    except InvalidUsernameError as exc:
        raise AppError(str(exc)) from exc

    candidate = base
    for suffix_n in range(1, 100):
        if not await user_manager.users.is_username_taken(candidate):
            return candidate
        suffix = f"_{suffix_n}"
        candidate = f"{base[: User.MAX_USERNAME_LENGTH - len(suffix)]}{suffix}"
    raise AppError("Не удалось подобрать свободный логин — укажите другой логин")


def _required_consent_types() -> set[str]:
    raw = settings.REGISTRATION_REQUIRED_CONSENTS.strip()
    if not raw:
        return set()
    return {part.strip() for part in raw.split(",") if part.strip()}


@router.post("/register", response_model=UserRead, status_code=201)
async def register_user(
    body: RegisterBody,
    request: Request,
    session: AsyncSession = Depends(get_session),
    user_manager: UserManager = Depends(get_user_manager),
):
    require_valid_captcha(body.captcha_token)
    accepted_types = {c.consent_type for c in body.consents}
    missing = _required_consent_types() - accepted_types
    if missing:
        raise AppError(f"Не приняты обязательные согласия: {', '.join(sorted(missing))}")

    try:
        User.validate_password(body.password, email=body.email, full_name=body.full_name)
    except InvalidPasswordError as exc:
        raise AppError(str(exc)) from exc

    from domains.users.infrastructure.auth_schemas import UserCreate

    username = await _unique_username(user_manager, body.email, body.username)
    try:
        created = await user_manager.create(
            UserCreate(email=body.email, password=body.password, username=username),
            request=request,
        )
    except fu_exceptions.UserAlreadyExists as exc:
        raise AppError("Пользователь с такой почтой или логином уже зарегистрирован") from exc
    now = datetime.now(UTC).replace(tzinfo=None)
    session.add(
        UserProfileModel(
            user_id=created.id,
            full_name=body.full_name,
            job_title=body.job_title,
            birth_day=body.birth_day,
            birth_month=body.birth_month,
        )
    )
    for entry in body.consents:
        session.add(
            ConsentRecordModel(
                user_id=created.id,
                consent_type=entry.consent_type,
                document_version_id=entry.document_version_id,
                accepted_at=now,
            )
        )
    await session.commit()
    return created
