"""Выдача публичной ссылки пульта и чтение урезанного снимка."""

from __future__ import annotations

import secrets
from datetime import UTC, datetime
from typing import Any
from uuid import UUID

from application.cockpit.dto import CockpitShareCreated
from application.cockpit.ports import AbstractCockpitSharePort
from common.exceptions.errors import NotFoundError
from domain.cockpit.share_policy import (
    COCKPIT_SHARE_RESOURCE_TYPE,
    public_cockpit_snapshot,
    share_expires_at,
    share_token_is_active,
)

_PUBLIC_PATH = "/api/v1/public/cockpit-reports/{token}"
_NOT_FOUND = "Сводка не найдена"


def _utc_now_naive() -> datetime:
    return datetime.now(UTC).replace(tzinfo=None)


class CockpitShareService:
    def __init__(self, store: AbstractCockpitSharePort) -> None:
        self._store = store

    async def create_share(self, *, organization_id: UUID, ttl_days: int) -> CockpitShareCreated:
        token = secrets.token_urlsafe(32)
        expires = share_expires_at(now=_utc_now_naive(), ttl_days=ttl_days)
        await self._store.save_token(
            token=token,
            resource_type=COCKPIT_SHARE_RESOURCE_TYPE,
            resource_id=organization_id,
            expires_at=expires,
        )
        await self._store.commit()
        return CockpitShareCreated(
            public_url=_PUBLIC_PATH.format(token=token),
            expires_at=expires.isoformat() + "Z",
        )

    async def load_public_snapshot(self, token: str) -> dict[str, Any]:
        record = await self._store.get_token(token)
        now = _utc_now_naive()
        if (
            record is None
            or record.resource_type != COCKPIT_SHARE_RESOURCE_TYPE
            or not share_token_is_active(expires_at=record.expires_at, now=now)
        ):
            raise NotFoundError(_NOT_FOUND)
        organization = await self._store.get_organization(record.resource_id)
        if organization is None:
            raise NotFoundError(_NOT_FOUND)
        radar = await self._store.load_radar(
            user_id=organization.owner_user_id,
            organization_id=organization.id,
        )
        feed = await self._store.load_feed(
            user_id=organization.owner_user_id,
            organization_id=organization.id,
        )
        return public_cockpit_snapshot(
            organization_id=str(organization.id),
            organization_name=organization.name,
            expires_at=record.expires_at,
            radar=radar,
            feed=feed,
        )
