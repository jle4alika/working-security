from __future__ import annotations

from typing import Any

from common.exceptions.errors import AppError

DEFAULT_RISK_THRESHOLDS: list[dict[str, Any]] = [
    {"code": "low", "label": "низкий", "min": 1, "max": 4},
    {"code": "medium", "label": "средний", "min": 5, "max": 9},
    {"code": "high", "label": "высокий", "min": 10, "max": 15},
    {"code": "extreme", "label": "экстремальный", "min": 16, "max": 25},
]

RULE_KEY = "risk_level_thresholds"


def risk_score(severity: int, probability: int) -> int:
    return severity * probability


def validate_scale_value(value: int, *, field: str) -> int:
    if not 1 <= value <= 5:
        raise AppError(f"{field} должна быть от 1 до 5")
    return value


def normalize_thresholds(raw: dict[str, Any] | None) -> list[dict[str, Any]]:
    if not raw:
        return list(DEFAULT_RISK_THRESHOLDS)
    levels = raw.get("levels")
    if not isinstance(levels, list) or not levels:
        return list(DEFAULT_RISK_THRESHOLDS)
    return levels


def risk_level_for_score(score: int, thresholds: list[dict[str, Any]]) -> dict[str, Any]:
    for level in thresholds:
        mn = int(level.get("min", 0))
        mx = int(level.get("max", 0))
        if mn <= score <= mx:
            return {
                "code": level.get("code", "unknown"),
                "label": level.get("label", ""),
                "min": mn,
                "max": mx,
            }
    return {"code": "out_of_range", "label": "", "min": None, "max": None}
