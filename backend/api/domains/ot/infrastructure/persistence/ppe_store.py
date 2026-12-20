"""SQL-хранилище выдач СИЗ М12."""

from __future__ import annotations

from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from domain.ppe.ports import AbstractPpeStore
from domain.ppe.records import EmployeeNameRecord, PpeIssueRecord, RiskCardRecord
from domains.ot.infrastructure.models import EmployeeModel, PpeIssueModel, RiskCardModel


def _issue_record(row: PpeIssueModel) -> PpeIssueRecord:
    return PpeIssueRecord(
        id=row.id,
        title=row.title,
        status=row.status,
        employee_id=row.employee_id,
        etn_profession_code=row.etn_profession_code,
        ppe_norm_code=row.ppe_norm_code,
        issue_date=row.issue_date,
        wear_days=row.wear_days,
        size_label=row.size_label,
        source_risk_card_id=row.source_risk_card_id,
        replacement_due_date=row.replacement_due_date,
        payload=dict(row.payload or {}),
    )


class SqlAlchemyPpeStore(AbstractPpeStore):
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def get_owned_issue(
        self, *, org_id: UUID, issue_id: UUID, owner_user_id: UUID
    ) -> PpeIssueRecord | None:
        r = await self._session.execute(
            select(PpeIssueModel).where(
                PpeIssueModel.id == issue_id,
                PpeIssueModel.organization_id == org_id,
                PpeIssueModel.owner_user_id == owner_user_id,
            )
        )
        row = r.scalar_one_or_none()
        return _issue_record(row) if row else None

    async def list_owned_issues(self, *, org_id: UUID, owner_user_id: UUID) -> list[PpeIssueRecord]:
        r = await self._session.execute(
            select(PpeIssueModel).where(
                PpeIssueModel.organization_id == org_id,
                PpeIssueModel.owner_user_id == owner_user_id,
            )
        )
        return [_issue_record(x) for x in r.scalars()]

    async def get_org_employee(
        self, *, org_id: UUID, employee_id: UUID
    ) -> EmployeeNameRecord | None:
        r = await self._session.execute(
            select(EmployeeModel).where(
                EmployeeModel.id == employee_id,
                EmployeeModel.organization_id == org_id,
            )
        )
        row = r.scalar_one_or_none()
        if row is None:
            return None
        return EmployeeNameRecord(id=row.id, full_name=row.full_name)

    async def get_owned_risk_card(
        self, *, org_id: UUID, risk_card_id: UUID, owner_user_id: UUID
    ) -> RiskCardRecord | None:
        r = await self._session.execute(
            select(RiskCardModel).where(
                RiskCardModel.id == risk_card_id,
                RiskCardModel.organization_id == org_id,
                RiskCardModel.owner_user_id == owner_user_id,
            )
        )
        row = r.scalar_one_or_none()
        if row is None:
            return None
        return RiskCardRecord(
            id=row.id,
            hazard_code=row.hazard_code,
            control_measures=list(row.control_measures or []),
            position_title=row.position_title,
            payload=dict(row.payload or {}),
        )

    async def save_issue(self, record: PpeIssueRecord) -> PpeIssueRecord:
        r = await self._session.execute(select(PpeIssueModel).where(PpeIssueModel.id == record.id))
        row = r.scalar_one()
        row.title = record.title
        row.status = record.status
        row.employee_id = record.employee_id
        row.etn_profession_code = record.etn_profession_code
        row.ppe_norm_code = record.ppe_norm_code
        row.issue_date = record.issue_date
        row.wear_days = record.wear_days
        row.size_label = record.size_label
        row.source_risk_card_id = record.source_risk_card_id
        row.replacement_due_date = record.replacement_due_date
        row.payload = record.payload
        await self._session.flush()
        await self._session.refresh(row)
        return _issue_record(row)

    async def add_issue(
        self, *, org_id: UUID, owner_user_id: UUID, record: PpeIssueRecord
    ) -> PpeIssueRecord:
        row = PpeIssueModel(
            id=record.id,
            organization_id=org_id,
            owner_user_id=owner_user_id,
            title=record.title,
            status=record.status,
            payload=record.payload,
            employee_id=record.employee_id,
            etn_profession_code=record.etn_profession_code,
            ppe_norm_code=record.ppe_norm_code,
            issue_date=record.issue_date,
            wear_days=record.wear_days,
            size_label=record.size_label,
            source_risk_card_id=record.source_risk_card_id,
            replacement_due_date=record.replacement_due_date,
        )
        self._session.add(row)
        await self._session.flush()
        await self._session.refresh(row)
        return _issue_record(row)

    async def commit(self) -> None:
        await self._session.commit()
