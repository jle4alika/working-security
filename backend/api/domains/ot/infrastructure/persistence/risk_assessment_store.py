"""SQL-хранилище карт риска М10."""

from __future__ import annotations

from typing import Any
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from domain.risk_assessment.ports import AbstractRiskAssessmentStore
from domain.risk_assessment.records import RiskCardRecord
from domain.risk_assessment.risk_scale import RULE_KEY, normalize_thresholds
from domains.ot.infrastructure.models import ConfigRuleModel, RiskCardModel


def _card_record(row: RiskCardModel) -> RiskCardRecord:
    return RiskCardRecord(
        id=row.id,
        title=row.title,
        status=row.status,
        position_title=row.position_title or "",
        hazard_code=row.hazard_code or "",
        severity=int(row.severity or 1),
        probability=int(row.probability or 1),
        residual_severity=row.residual_severity,
        residual_probability=row.residual_probability,
        control_measures=list(row.control_measures) if row.control_measures else None,
        payload=dict(row.payload or {}),
    )


class SqlAlchemyRiskAssessmentStore(AbstractRiskAssessmentStore):
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def get_owned_card(
        self, *, org_id: UUID, card_id: UUID, owner_user_id: UUID
    ) -> RiskCardRecord | None:
        r = await self._session.execute(
            select(RiskCardModel).where(
                RiskCardModel.id == card_id,
                RiskCardModel.organization_id == org_id,
                RiskCardModel.owner_user_id == owner_user_id,
            )
        )
        row = r.scalar_one_or_none()
        return _card_record(row) if row else None

    async def save_card(self, record: RiskCardRecord) -> RiskCardRecord:
        r = await self._session.execute(select(RiskCardModel).where(RiskCardModel.id == record.id))
        row = r.scalar_one()
        row.title = record.title
        row.status = record.status
        row.position_title = record.position_title
        row.hazard_code = record.hazard_code
        row.severity = record.severity
        row.probability = record.probability
        row.residual_severity = record.residual_severity
        row.residual_probability = record.residual_probability
        row.control_measures = record.control_measures
        row.payload = record.payload
        return _card_record(row)

    async def load_risk_thresholds(self) -> list[dict[str, Any]]:
        r = await self._session.execute(
            select(ConfigRuleModel).where(ConfigRuleModel.rule_key == RULE_KEY).limit(1)
        )
        rule = r.scalar_one_or_none()
        return normalize_thresholds(rule.value if rule else None)

    async def commit(self) -> None:
        await self._session.commit()
