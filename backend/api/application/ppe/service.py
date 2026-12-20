"""Сценарии М12: выдача, просрочка замены, СИЗ из риска, контекст выгрузки."""

from __future__ import annotations

from datetime import date
from typing import Any
from uuid import UUID, uuid4

from common.exceptions.errors import NotFoundError
from domain.ppe.ports import AbstractPpeStore
from domain.ppe.ppe_rules import (
    is_replacement_overdue,
    ppe_suggestions_from_risk,
    replacement_due_date,
)
from domain.ppe.records import PpeIssueRecord


def issue_json(row: PpeIssueRecord) -> dict[str, Any]:
    overdue = is_replacement_overdue(row.replacement_due_date)
    return {
        "id": str(row.id),
        "title": row.title,
        "status": row.status,
        "employee_id": str(row.employee_id) if row.employee_id else None,
        "etn_profession_code": row.etn_profession_code,
        "ppe_norm_code": row.ppe_norm_code,
        "issue_date": row.issue_date.isoformat() if row.issue_date else None,
        "wear_days": row.wear_days,
        "size_label": row.size_label,
        "source_risk_card_id": str(row.source_risk_card_id) if row.source_risk_card_id else None,
        "replacement_due_date": (
            row.replacement_due_date.isoformat() if row.replacement_due_date else None
        ),
        "replacement_overdue": overdue,
        "payload": row.payload,
    }


class PpeService:
    def __init__(self, store: AbstractPpeStore) -> None:
        self._store = store

    async def require_issue(
        self, *, org_id: UUID, issue_id: UUID, owner_user_id: UUID
    ) -> PpeIssueRecord:
        row = await self._store.get_owned_issue(
            org_id=org_id, issue_id=issue_id, owner_user_id=owner_user_id
        )
        if row is None:
            raise NotFoundError("Выдача СИЗ не найдена")
        return row

    async def require_employee(self, *, org_id: UUID, employee_id: UUID):
        emp = await self._store.get_org_employee(org_id=org_id, employee_id=employee_id)
        if emp is None:
            raise NotFoundError("Работник не найден")
        return emp

    async def patch_issue(
        self,
        *,
        org_id: UUID,
        issue_id: UUID,
        owner_user_id: UUID,
        title: str | None = None,
        status: str | None = None,
        employee_id: UUID | None = None,
        etn_profession_code: str | None = None,
        ppe_norm_code: str | None = None,
        issue_date: date | None = None,
        wear_days: int | None = None,
        size_label: str | None = None,
        payload: dict | None = None,
    ) -> dict[str, Any]:
        row = await self.require_issue(
            org_id=org_id, issue_id=issue_id, owner_user_id=owner_user_id
        )
        if employee_id is not None:
            await self.require_employee(org_id=org_id, employee_id=employee_id)
            row.employee_id = employee_id
        if title is not None:
            row.title = title
        if status is not None:
            row.status = status
        if etn_profession_code is not None:
            row.etn_profession_code = etn_profession_code
        if ppe_norm_code is not None:
            row.ppe_norm_code = ppe_norm_code
        if issue_date is not None:
            row.issue_date = issue_date
        if wear_days is not None:
            row.wear_days = wear_days
        if size_label is not None:
            row.size_label = size_label
        if payload is not None:
            row.payload = payload
        if row.issue_date and row.wear_days:
            row.replacement_due_date = replacement_due_date(row.issue_date, row.wear_days)
        saved = await self._store.save_issue(row)
        await self._store.commit()
        return issue_json(saved)

    async def overdue_replacements(self, *, org_id: UUID, owner_user_id: UUID) -> dict[str, Any]:
        items = []
        for row in await self._store.list_owned_issues(org_id=org_id, owner_user_id=owner_user_id):
            data = issue_json(row)
            if data["replacement_overdue"]:
                items.append(data)
        return {"items": items, "count": len(items)}

    async def create_from_risk(
        self,
        *,
        org_id: UUID,
        owner_user_id: UUID,
        risk_card_id: UUID,
        employee_id: UUID,
        issue_date: date | None,
        wear_days: int,
        size_label: str,
        ppe_norm_code: str | None,
    ) -> dict[str, Any]:
        risk = await self._store.get_owned_risk_card(
            org_id=org_id, risk_card_id=risk_card_id, owner_user_id=owner_user_id
        )
        if risk is None:
            raise NotFoundError("Карта риска не найдена")
        await self.require_employee(org_id=org_id, employee_id=employee_id)
        suggestions = ppe_suggestions_from_risk(
            {
                "hazard_code": risk.hazard_code,
                "control_measures": risk.control_measures,
                **risk.payload,
            }
        )
        norm_code = ppe_norm_code or suggestions[0]["ppe_norm_code"]
        norm_title = next(
            (s["title"] for s in suggestions if s["ppe_norm_code"] == norm_code), norm_code
        )
        issued_on = issue_date or date.today()
        due = replacement_due_date(issued_on, wear_days)
        record = PpeIssueRecord(
            id=uuid4(),
            title=f"СИЗ: {norm_title}",
            status="issued",
            employee_id=employee_id,
            etn_profession_code=risk.position_title[:64],
            ppe_norm_code=norm_code,
            issue_date=issued_on,
            wear_days=wear_days,
            size_label=size_label,
            source_risk_card_id=risk_card_id,
            replacement_due_date=due,
            payload={"from_risk_card_id": str(risk_card_id)},
        )
        saved = await self._store.add_issue(
            org_id=org_id, owner_user_id=owner_user_id, record=record
        )
        await self._store.commit()
        return issue_json(saved)

    async def export_context(
        self, *, org_id: UUID, issue_id: UUID, owner_user_id: UUID
    ) -> dict[str, Any]:
        issue = await self.require_issue(
            org_id=org_id, issue_id=issue_id, owner_user_id=owner_user_id
        )
        employee_name = ""
        if issue.employee_id:
            emp = await self._store.get_org_employee(org_id=org_id, employee_id=issue.employee_id)
            employee_name = emp.full_name if emp else ""
        return {
            "title": f"СИЗ: {issue.title}",
            "issue_title": issue.title,
            "organization_id": str(org_id),
            "issue_id": str(issue.id),
            "employee_id": str(issue.employee_id) if issue.employee_id else None,
            "employee_name": employee_name,
            "etn_profession_code": issue.etn_profession_code,
            "ppe_norm_code": issue.ppe_norm_code,
            "issue_date": issue.issue_date.isoformat() if issue.issue_date else None,
            "wear_days": issue.wear_days,
            "size_label": issue.size_label,
            "replacement_due_date": (
                issue.replacement_due_date.isoformat() if issue.replacement_due_date else None
            ),
            "replacement_overdue": is_replacement_overdue(issue.replacement_due_date),
        }
