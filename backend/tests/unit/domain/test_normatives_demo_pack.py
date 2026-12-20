"""Демо-пакет ``data/normatives`` — структура без претензии на корпус заказчика."""

from __future__ import annotations

import json

from common.normatives import NORMATIVES_DIR, normatives_file
from domain.ppe.ppe_rules import ETN_PROFESSIONS
from domain.risk_assessment.hazard_demo import demo_hazards
from infrastructure.importers.audit_checklist import parse_checklist_upload


def test_normatives_directory_has_demo_readme() -> None:
    readme = normatives_file("README.md")
    assert readme.is_file()
    text = readme.read_text(encoding="utf-8")
    assert "DEMO" in text


def test_checklist_demo_pack_parses() -> None:
    path = normatives_file("checklist_m01.json")
    payload = json.loads(path.read_text(encoding="utf-8"))
    assert payload.get("demo") is True
    assert len(payload["items"]) >= 30
    parsed = parse_checklist_upload(
        path.read_bytes(),
        filename="checklist_m01.json",
        content_type="application/json",
    )
    assert len(parsed) == len(payload["items"])


def test_etn_and_hazards_demo_loaded() -> None:
    assert len(ETN_PROFESSIONS) >= 20
    hazards = demo_hazards()
    assert len(hazards) >= 15
    assert NORMATIVES_DIR.is_dir()
