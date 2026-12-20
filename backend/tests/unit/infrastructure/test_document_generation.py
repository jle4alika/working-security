from __future__ import annotations

from infrastructure.document_generation import render_document


def test_render_document_audit_report_word() -> None:
    data = render_document(
        "audit.report_word",
        organization_id="org-demo",
        context={"title": "Тест", "paragraphs": ["строка 1", "строка 2"]},
    )
    assert isinstance(data, bytes)
    assert len(data) > 100
    assert data[:2] == b"PK"


def test_render_document_unknown_template_raises() -> None:
    import pytest

    from common.exceptions.errors import AppError

    with pytest.raises(AppError, match="не зарегистрирован"):
        render_document("missing.template_code", context={})
