"""Приёмка: демо-пакет нормативов и новые exports М03/М18–М21."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from common.normatives import normatives_file
from infrastructure.document_generation import render_document


@pytest.mark.acceptance
def test_acceptance_normatives_checklist_demo_size() -> None:
    payload = json.loads(normatives_file("checklist_m01.json").read_text(encoding="utf-8"))
    assert payload.get("demo") is True
    assert 30 <= len(payload["items"]) <= 50


@pytest.mark.acceptance
def test_acceptance_new_document_templates_render() -> None:
    for code, ctx in (
        ("instructions.instruction_xlsx", {"title": "Инструкция", "project_id": "p1"}),
        ("exams.session_word", {"title": "Экзамен", "resource_id": "s1"}),
        ("plant3d.site_xlsx", {"title": "Площадка", "resource_id": "site1"}),
    ):
        data = render_document(code, organization_id="org-demo", context=ctx)
        assert data.startswith(b"PK")


@pytest.mark.acceptance
def test_acceptance_reference_import_demo_committed_flag_documented() -> None:
    readme = Path(normatives_file("README.md"))
    text = readme.read_text(encoding="utf-8")
    assert "committed_to_target" in text
