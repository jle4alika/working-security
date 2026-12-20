"""Демо-валидация JSON admin-импорта справочников."""

from __future__ import annotations

import json
from pathlib import Path

from domain.imports.reference_kinds import resolve_reference_import_kind
from domain.imports.reference_payload import validate_demo_payload
from common.exceptions.errors import NotFoundError
import pytest

_DEMO = Path(__file__).resolve().parents[3] / "api" / "data" / "demo_packs"


def test_unknown_kind_raises_not_found() -> None:
    with pytest.raises(NotFoundError):
        resolve_reference_import_kind("not_a_kind")


def test_demo_exam_questions_json_is_valid() -> None:
    payload = json.loads(
        (_DEMO / "appendix_g_exam_questions_demo.json").read_text(encoding="utf-8")
    )
    errors, summary = validate_demo_payload("appendix_g_exam_questions", payload)
    assert errors == []
    assert summary["row_count"] == 7
    assert summary["demo"] is True


def test_demo_employees_json_is_valid() -> None:
    payload = json.loads((_DEMO / "appendix_g_employees_demo.json").read_text(encoding="utf-8"))
    errors, summary = validate_demo_payload("appendix_g_employees", payload)
    assert errors == []
    assert summary["row_count"] == 1


def test_employees_without_full_name_is_invalid() -> None:
    errors, _summary = validate_demo_payload(
        "appendix_g_employees", {"employees": [{"position_title": "x"}]}
    )
    assert errors
    assert errors[0]["field"] == "full_name"


def test_kind_without_customer_schema_is_not_silently_valid() -> None:
    errors, summary = validate_demo_payload("appendix_g_ppe_etn", {"rows": []})
    assert errors
    assert summary["parser"] == "pending_customer_schema"
