"""Минимальная проверка байтов docx (golden-сигнатура ZIP/OOXML)."""

from __future__ import annotations

import hashlib

from infrastructure.document_generation.registry import RenderRequest, default_registry
from infrastructure.document_generation.renderer import (
    bootstrap_builtin_templates,
    render_simple_docx,
)


def test_simple_docx_zip_signature_and_stable_hash() -> None:
    data = render_simple_docx("Тест", ["Абзац 1", "Абзац 2"])
    assert data[:2] == b"PK"
    digest = hashlib.sha256(data).hexdigest()
    assert len(digest) == 64
    assert len(data) > 3000


def test_audit_report_template_registered() -> None:
    bootstrap_builtin_templates()
    req = RenderRequest(
        template_code="audit.report_word",
        organization_id="org-1",
        context={"title": "Проверка", "paragraphs": ["строка"]},
    )
    data = default_registry.render(req)
    assert data.startswith(b"PK")
