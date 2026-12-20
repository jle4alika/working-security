from __future__ import annotations

import pytest

from common.exceptions.errors import AppError
from domain.risk_assessment.risk_scale import (
    DEFAULT_RISK_THRESHOLDS,
    risk_level_for_score,
    risk_score,
    validate_scale_value,
)


def test_risk_score_is_product() -> None:
    assert risk_score(4, 5) == 20


def test_default_levels_match_tz_bands() -> None:
    assert risk_level_for_score(4, DEFAULT_RISK_THRESHOLDS)["code"] == "low"
    assert risk_level_for_score(9, DEFAULT_RISK_THRESHOLDS)["code"] == "medium"
    assert risk_level_for_score(15, DEFAULT_RISK_THRESHOLDS)["code"] == "high"
    assert risk_level_for_score(25, DEFAULT_RISK_THRESHOLDS)["code"] == "extreme"


def test_validate_scale_value_rejects_out_of_range() -> None:
    with pytest.raises(AppError):
        validate_scale_value(6, field="severity")
