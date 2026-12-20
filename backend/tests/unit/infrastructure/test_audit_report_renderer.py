from __future__ import annotations

from docx import Document
from io import BytesIO

from infrastructure.document_generation import render_document


def test_audit_report_word_includes_penalties_and_items() -> None:
    data = render_document(
        "audit.report_word",
        organization_id="org-1",
        context={
            "title": "Тест",
            "payload": {"penalties": {"dl": 1000, "ip": 2000}},
            "items": [{"text": "Пункт 1", "answer": "нет", "penalties": {"ul": 5000}}],
        },
    )
    doc = Document(BytesIO(data))
    text = "\n".join(p.text for p in doc.paragraphs)
    assert "Штрафы" in text or "штраф" in text.lower()
    assert "Пункт 1" in text


def test_audit_report_word_includes_remediation_plan() -> None:
    data = render_document(
        "audit.report_word",
        organization_id="org-1",
        context={
            "title": "Тест",
            "inspection_date": "2026-01-20",
            "remediation_plan": {"items": [{"title": "Закрыть выход"}]},
            "items": [],
        },
    )
    doc = Document(BytesIO(data))
    text = "\n".join(p.text for p in doc.paragraphs)
    assert "План устранения" in text
    assert "Закрыть выход" in text


def test_audit_report_word_appendix_b_section_headings() -> None:
    data = render_document(
        "audit.report_word",
        organization_id="org-1",
        context={"title": "Тест", "items": [], "inspection_date": "2026-01-20"},
    )
    doc = Document(BytesIO(data))
    text = "\n".join(p.text for p in doc.paragraphs)
    assert "Шаблон отчёта аудита" in text
    assert "Титульный лист" in text
    assert "Оглавление" in text
    assert "Диаграммы и аналитика" in text
