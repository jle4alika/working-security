"""Сценарии М08: кампания медосмотра и контекст выгрузки."""

from __future__ import annotations

from typing import Any
from uuid import UUID

from common.exceptions.errors import AppError, NotFoundError
from domain.medical.campaign_workflow import WORKFLOW_STATUSES, can_transition
from domain.medical.ports import AbstractMedicalStore
from domain.medical.records import MedicalCampaignRecord


def campaign_json(row: MedicalCampaignRecord) -> dict[str, Any]:
    return {
        "id": str(row.id),
        "title": row.title,
        "status": row.status,
        "campaign_year": row.campaign_year,
        "campaign_kind": row.campaign_kind,
        "workflow_status": row.workflow_status,
        "payload": row.payload,
    }


class MedicalService:
    def __init__(self, store: AbstractMedicalStore) -> None:
        self._store = store

    async def require_campaign(
        self, *, org_id: UUID, campaign_id: UUID, owner_user_id: UUID
    ) -> MedicalCampaignRecord:
        row = await self._store.get_owned_campaign(
            org_id=org_id, campaign_id=campaign_id, owner_user_id=owner_user_id
        )
        if row is None:
            raise NotFoundError("Кампания не найдена")
        return row

    async def patch_campaign(
        self,
        *,
        org_id: UUID,
        campaign_id: UUID,
        owner_user_id: UUID,
        title: str | None = None,
        status: str | None = None,
        campaign_year: int | None = None,
        campaign_kind: str | None = None,
        workflow_status: str | None = None,
        payload: dict | None = None,
    ) -> dict[str, Any]:
        row = await self.require_campaign(
            org_id=org_id, campaign_id=campaign_id, owner_user_id=owner_user_id
        )
        if workflow_status is not None:
            if workflow_status not in WORKFLOW_STATUSES:
                raise AppError(f"Недопустимый workflow_status: {workflow_status}")
            if workflow_status != row.workflow_status and not can_transition(
                row.workflow_status, workflow_status
            ):
                raise AppError(f"Переход {row.workflow_status} → {workflow_status} недопустим")
        if row.workflow_status == "closed" and any(
            v is not None for v in (title, campaign_year, campaign_kind, payload)
        ):
            raise AppError("Завершённую кампанию нельзя редактировать")
        if title is not None:
            row.title = title
        if status is not None:
            row.status = status
        if campaign_year is not None:
            row.campaign_year = campaign_year
        if campaign_kind is not None:
            row.campaign_kind = campaign_kind
        if workflow_status is not None:
            row.workflow_status = workflow_status
        if payload is not None:
            row.payload = payload
        saved = await self._store.save_campaign(row)
        await self._store.commit()
        return campaign_json(saved)

    async def activate(
        self, *, org_id: UUID, campaign_id: UUID, owner_user_id: UUID
    ) -> dict[str, Any]:
        row = await self.require_campaign(
            org_id=org_id, campaign_id=campaign_id, owner_user_id=owner_user_id
        )
        if not can_transition(row.workflow_status, "active"):
            raise AppError(f"Нельзя активировать кампанию в статусе {row.workflow_status}")
        if row.campaign_year is None:
            raise AppError("Укажите campaign_year перед активацией")
        row.workflow_status = "active"
        row.status = "active"
        saved = await self._store.save_campaign(row)
        await self._store.commit()
        return campaign_json(saved)

    async def close(
        self, *, org_id: UUID, campaign_id: UUID, owner_user_id: UUID
    ) -> dict[str, Any]:
        row = await self.require_campaign(
            org_id=org_id, campaign_id=campaign_id, owner_user_id=owner_user_id
        )
        if not can_transition(row.workflow_status, "closed"):
            raise AppError(f"Нельзя закрыть кампанию в статусе {row.workflow_status}")
        row.workflow_status = "closed"
        row.status = "closed"
        saved = await self._store.save_campaign(row)
        await self._store.commit()
        return campaign_json(saved)

    async def eligible_employees_preview(
        self, *, org_id: UUID, campaign_id: UUID, owner_user_id: UUID
    ) -> dict[str, Any]:
        await self.require_campaign(
            org_id=org_id, campaign_id=campaign_id, owner_user_id=owner_user_id
        )
        previews = await self._store.list_org_employee_previews(org_id=org_id)
        total = await self._store.count_org_employees(org_id=org_id)
        return {
            "campaign_id": str(campaign_id),
            "selection_rule": "all_active_in_org_preview",
            "total_employees": total,
            "preview": [
                {
                    "employee_id": str(e.id),
                    "full_name": e.full_name,
                    "position_title": e.position_title,
                }
                for e in previews
            ],
        }

    async def export_context(
        self, *, org_id: UUID, campaign_id: UUID, owner_user_id: UUID
    ) -> dict[str, Any]:
        campaign = await self.require_campaign(
            org_id=org_id, campaign_id=campaign_id, owner_user_id=owner_user_id
        )
        previews = await self._store.list_org_employee_previews(org_id=org_id)
        employees = [
            {
                "employee_id": str(e.id),
                "full_name": e.full_name,
                "position_title": e.position_title,
            }
            for e in previews
        ]
        return {
            "title": f"Медосмотр: {campaign.title}",
            "organization_id": str(org_id),
            "campaign_id": str(campaign.id),
            "campaign_year": campaign.campaign_year,
            "campaign_kind": campaign.campaign_kind,
            "workflow_status": campaign.workflow_status,
            "status": campaign.status,
            "employees": employees,
        }
