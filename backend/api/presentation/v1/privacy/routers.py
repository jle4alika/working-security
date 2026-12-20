from __future__ import annotations

from datetime import UTC, datetime, timedelta

from fastapi import APIRouter, Depends
from pydantic import BaseModel, EmailStr
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from core.config import settings
from domains.ot.infrastructure.models import DataSubjectRequestModel, UserProfileModel
from domains.users.infrastructure.models import UserModel
from domains.users.infrastructure.auth import current_active_user
from infrastructure.postgres.session import get_session

router = APIRouter(prefix="/privacy", tags=["privacy"])


class DataRequestBody(BaseModel):
    kind: str
    email: EmailStr
    text: str = ""


@router.post("/requests", status_code=201)
async def create_data_request(body: DataRequestBody, session: AsyncSession = Depends(get_session)):
    now = datetime.now(UTC).replace(tzinfo=None)
    sla_due = now + timedelta(days=settings.PRIVACY_REQUEST_SLA_DAYS)
    row = DataSubjectRequestModel(
        kind=body.kind,
        contact_email=str(body.email),
        body_text=body.text,
        sla_due_at=sla_due,
    )
    session.add(row)
    await session.commit()
    await session.refresh(row)
    return {
        "status": "accepted",
        "kind": body.kind,
        "id": str(row.id),
        "sla_due_at": row.sla_due_at.isoformat() if row.sla_due_at else None,
    }


@router.patch("/me/consents")
async def patch_consents(
    mailing_opt_in: bool | None = None,
    user: UserModel = Depends(current_active_user),
    session: AsyncSession = Depends(get_session),
):
    profile = (
        await session.execute(select(UserProfileModel).where(UserProfileModel.user_id == user.id))
    ).scalar_one_or_none()
    if profile is None:
        profile = UserProfileModel(user_id=user.id)
        session.add(profile)
    if mailing_opt_in is not None:
        profile.mailing_opt_in = mailing_opt_in
    await session.commit()
    await session.refresh(profile)
    stored = profile.mailing_opt_in
    return {"user_id": str(user.id), "mailing_opt_in": stored}
