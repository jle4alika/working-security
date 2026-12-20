"""Порт хранения карт риска и порогов М10."""

from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Any
from uuid import UUID

from domain.risk_assessment.records import RiskCardRecord


class AbstractRiskAssessmentStore(ABC):
    @abstractmethod
    async def get_owned_card(
        self, *, org_id: UUID, card_id: UUID, owner_user_id: UUID
    ) -> RiskCardRecord | None: ...

    @abstractmethod
    async def save_card(self, record: RiskCardRecord) -> RiskCardRecord: ...

    @abstractmethod
    async def load_risk_thresholds(self) -> list[dict[str, Any]]: ...

    @abstractmethod
    async def commit(self) -> None: ...
