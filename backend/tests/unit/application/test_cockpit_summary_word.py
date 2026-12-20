"""Контекст краткой Word-сводки пульта."""

from __future__ import annotations

from application.cockpit.summary_word import build_cockpit_summary_word_context
from infrastructure.document_generation import render_document


def test_summary_word_context_and_renderer() -> None:
    context = build_cockpit_summary_word_context(
        {
            "global_index": 70,
            "directions": {"training": {"value": 70, "status": "warning"}},
            "tasks": [{"title": "Просрочено предписание"}],
        }
    )
    assert context["title"]
    assert any("Глобальный индекс: 70" in p for p in context["paragraphs"])
    data = render_document("cockpit.summary_word", context=context)
    assert data.startswith(b"PK")
