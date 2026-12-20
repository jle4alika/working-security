"""Порт хранения выдач СИЗ М12."""

from __future__ import annotations

from abc import ABC, abstractmethod
from uuid import UUID

from domain.ppe.records import EmployeeNameRecord, PpeIssueRecord, RiskCardRecord


class AbstractPpeStore(ABC):
    @abstractmethod
    async def get_owned_issue(
        self, *, org_id: UUID, issue_id: UUID, owner_user_id: UUID
    ) -> PpeIssueRecord | None: ...

    @abstractmethod
    async def list_owned_issues(
        self, *, org_id: UUID, owner_user_id: UUID
    ) -> list[PpeIssueRecord]: ...

    @abstractmethod
    async def get_org_employee(
        self, *, org_id: UUID, employee_id: UUID
    ) -> EmployeeNameRecord | None: ...

    @abstractmethod
    async def get_owned_risk_card(
        self, *, org_id: UUID, risk_card_id: UUID, owner_user_id: UUID
    ) -> RiskCardRecord | None: ...

    @abstractmethod
    async def save_issue(self, record: PpeIssueRecord) -> PpeIssueRecord: ...

    @abstractmethod
    async def add_issue(
        self, *, org_id: UUID, owner_user_id: UUID, record: PpeIssueRecord
    ) -> PpeIssueRecord: ...

    @abstractmethod
    async def commit(self) -> None: ...
