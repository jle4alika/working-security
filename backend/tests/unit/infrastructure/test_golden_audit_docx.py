from __future__ import annotations

import hashlib
from io import BytesIO

from docx import Document

from infrastructure.document_generation import render_document

_GOLDEN_CONTEXT = {
    "title": "Аудит демо",
    "organization_id": "00000000-0000-0000-0000-000000000099",
    "inspection_date": "2026-03-15",
    "status": "completed",
    "penalties": {"dl": 1000},
    "items": [
        {
            "text": "Пожарный выход",
            "answer": "нет",
            "legal_basis": "ст. 5.27.1 КоАП",
        }
    ],
    "remediation_plan": {"items": [{"title": "Устранить замечание"}]},
}

# Файл templates/app_b/M01_audit_report.docx + секции build_audit_report_sections.
_EXPECTED_TEXT_SHA256 = "25e04d68a6a83c97272c9d4bb39a8a758b85beb7efa16dbd39387429e0fe5300"
_EXPECTED_MIN_SIZE = 36_500


def _paragraph_text_snapshot(data: bytes) -> str:
    doc = Document(BytesIO(data))
    return "\n".join(p.text for p in doc.paragraphs)


def test_audit_report_word_golden_size_and_hash() -> None:
    data = render_document(
        "audit.report_word",
        organization_id=_GOLDEN_CONTEXT["organization_id"],
        context=dict(_GOLDEN_CONTEXT),
    )
    assert data[:2] == b"PK"
    assert len(data) >= _EXPECTED_MIN_SIZE
    snapshot = _paragraph_text_snapshot(data)
    assert hashlib.sha256(snapshot.encode("utf-8")).hexdigest() == _EXPECTED_TEXT_SHA256
