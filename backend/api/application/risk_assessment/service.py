"""Сценарии М10: карта риска, балл, выгрузка."""

from __future__ import annotations

from typing import Any
from uuid import UUID

from common.exceptions.errors import NotFoundError
from domain.risk_assessment.hazard_demo import lookup_demo_hazard
from domain.risk_assessment.ports import AbstractRiskAssessmentStore
from domain.risk_assessment.records import RiskCardRecord
from domain.risk_assessment.risk_scale import (
    risk_level_for_score,
    risk_score,
    validate_scale_value,
)


def risk_card_json(row: RiskCardRecord, thresholds: list[dict]) -> dict[str, Any]:
    score = risk_score(row.severity, row.probability)
    level = risk_level_for_score(score, thresholds)
    residual_score = None
    residual_level = None
    if row.residual_severity is not None and row.residual_probability is not None:
        residual_score = risk_score(row.residual_severity, row.residual_probability)
        residual_level = risk_level_for_score(residual_score, thresholds)
    hazard = lookup_demo_hazard(row.hazard_code)
    return {
        "id": str(row.id),
        "title": row.title,
        "status": row.status,
        "position_title": row.position_title,
        "hazard_code": row.hazard_code,
        "hazard_demo_title": hazard.get("title") if hazard else None,
        "severity": row.severity,
        "probability": row.probability,
        "risk_score": score,
        "risk_level": level,
        "residual_severity": row.residual_severity,
        "residual_probability": row.residual_probability,
        "residual_risk_score": residual_score,
        "residual_risk_level": residual_level,
        "control_measures": row.control_measures,
        "payload": row.payload,
    }


class RiskAssessmentService:
    def __init__(self, store: AbstractRiskAssessmentStore) -> None:
        self._store = store

    async def require_card(
        self, *, org_id: UUID, card_id: UUID, owner_user_id: UUID
    ) -> RiskCardRecord:
        row = await self._store.get_owned_card(
            org_id=org_id, card_id=card_id, owner_user_id=owner_user_id
        )
        if row is None:
            raise NotFoundError("Карта риска не найдена")
        return row

    async def patch_card(
        self,
        *,
        org_id: UUID,
        card_id: UUID,
        owner_user_id: UUID,
        title: str | None = None,
        status: str | None = None,
        position_title: str | None = None,
        hazard_code: str | None = None,
        severity: int | None = None,
        probability: int | None = None,
        residual_severity: int | None = None,
        residual_probability: int | None = None,
        control_measures: list | None = None,
        payload: dict | None = None,
    ) -> dict[str, Any]:
        row = await self.require_card(org_id=org_id, card_id=card_id, owner_user_id=owner_user_id)
        if severity is not None:
            validate_scale_value(severity, field="severity")
            row.severity = severity
        if probability is not None:
            validate_scale_value(probability, field="probability")
            row.probability = probability
        if residual_severity is not None:
            validate_scale_value(residual_severity, field="residual_severity")
            row.residual_severity = residual_severity
        if residual_probability is not None:
            validate_scale_value(residual_probability, field="residual_probability")
            row.residual_probability = residual_probability
        if title is not None:
            row.title = title
        if status is not None:
            row.status = status
        if position_title is not None:
            row.position_title = position_title
        if hazard_code is not None:
            row.hazard_code = hazard_code
        if control_measures is not None:
            row.control_measures = control_measures
        if payload is not None:
            row.payload = payload
        thresholds = await self._store.load_risk_thresholds()
        saved = await self._store.save_card(row)
        await self._store.commit()
        return risk_card_json(saved, thresholds)

    async def score_view(
        self, *, org_id: UUID, card_id: UUID, owner_user_id: UUID
    ) -> dict[str, Any]:
        row = await self.require_card(org_id=org_id, card_id=card_id, owner_user_id=owner_user_id)
        thresholds = await self._store.load_risk_thresholds()
        return risk_card_json(row, thresholds)

    async def export_context(
        self, *, org_id: UUID, card_id: UUID, owner_user_id: UUID
    ) -> dict[str, Any]:
        card = await self.require_card(org_id=org_id, card_id=card_id, owner_user_id=owner_user_id)
        thresholds = await self._store.load_risk_thresholds()
        data = risk_card_json(card, thresholds)
        return {
            "title": f"Карта риска: {card.title}",
            "organization_id": str(org_id),
            "card_id": str(card.id),
            "position_title": card.position_title,
            "hazard_code": card.hazard_code,
            "severity": card.severity,
            "probability": card.probability,
            "risk_score": data["risk_score"],
            "control_measures": card.control_measures or [],
        }
