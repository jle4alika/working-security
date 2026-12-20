from __future__ import annotations

import uuid
from io import BytesIO
from unittest.mock import AsyncMock, MagicMock, patch

import pytest
from docx import Document

from infrastructure.document_generation.bootstrap_db_templates import (
    bootstrap_template_metadata_from_db,
    register_template_from_db_row,
)
from infrastructure.document_generation.registry import render_document


def test_repo_docx_used_without_db_catalog() -> None:
    """Файлы app_b подключены при импорте, каталог document_templates не нужен."""
    audit = render_document(
        "audit.report_word",
        organization_id="org-disk",
        context={
            "title": "Отчёт с диска",
            "inspection_date": "2026-04-01",
            "items": [{"text": "Пункт с диска", "answer": "нет"}],
        },
    )
    audit_doc = Document(BytesIO(audit))
    audit_text = "\n".join(p.text for p in audit_doc.paragraphs)
    assert "Шаблон отчёта аудита" in audit_text
    assert "Отчёт с диска" in audit_text
    assert "Пункт с диска" in audit_text

    rx = render_document(
        "prescriptions.prescription_word",
        organization_id="org-disk",
        context={
            "title": "Предписание с диска",
            "round_id": "round-1",
            "stage": "II",
            "violations": [{"department_name": "Цех", "measure": "Оградить проём"}],
        },
    )
    rx_doc = Document(BytesIO(rx))
    rx_text = "\n".join(p.text for p in rx_doc.paragraphs)
    assert "Шаблон предписания" in rx_text
    assert "Предписание с диска" in rx_text
    assert "Оградить проём" in rx_text
    assert "Ступень обхода: II" in rx_text

    readme = render_document(
        "document_pack.readme_word",
        organization_id="org-disk",
        context={"title": "Пакет", "org_name": "ООО Поле", "inn": "7700000000"},
    )
    readme_doc = Document(BytesIO(readme))
    readme_text = "\n".join(p.text for p in readme_doc.paragraphs)
    assert "Пакет документов" in readme_text
    assert "ООО Поле" in readme_text
    assert "7700000000" in readme_text


def test_register_template_from_db_file_renderer_uses_disk() -> None:
    code = f"custom.audit_disk_{uuid.uuid4().hex[:6]}"
    register_template_from_db_row(
        code,
        "templates/app_b/M01_audit_report.docx",
    )
    data = render_document(
        code,
        organization_id="org-demo",
        context={"title": "Демо", "inspection_date": "2026-02-01", "items": []},
    )
    assert data[:2] == b"PK"
    doc = Document(BytesIO(data))
    text = "\n".join(p.text for p in doc.paragraphs)
    assert "Демо" in text
    assert "org-demo" in text


def test_register_template_empty_storage_key_keeps_builtin() -> None:
    register_template_from_db_row("audit.report_word", "")
    data = render_document(
        "audit.report_word",
        organization_id="org-2",
        context={"title": "X", "items": [], "inspection_date": "2026-01-01"},
    )
    assert data[:2] == b"PK"
    doc = Document(BytesIO(data))
    text = "\n".join(p.text for p in doc.paragraphs)
    assert "Титульный лист" in text


@pytest.mark.asyncio
async def test_bootstrap_template_metadata_from_db_with_storage_key() -> None:
    session = AsyncMock()
    result = MagicMock()
    result.all.return_value = [
        ("prescriptions.prescription_word", "templates/app_b/M02_prescription.docx"),
    ]
    session.execute = AsyncMock(return_value=result)

    conn = AsyncMock()
    conn.run_sync = AsyncMock(return_value=True)

    class _ConnectCtx:
        async def __aenter__(self):
            return conn

        async def __aexit__(self, *args):
            return None

    engine_mock = MagicMock()
    engine_mock.connect.return_value = _ConnectCtx()

    with patch(
        "infrastructure.document_generation.bootstrap_db_templates.engine",
        engine_mock,
    ):
        count = await bootstrap_template_metadata_from_db(session)

    assert count == 1
    data = render_document(
        "prescriptions.prescription_word",
        organization_id="org-p",
        context={"title": "Предписание 1", "round_id": "r-9"},
    )
    assert b"org-p" in data or b"PK" in data[:2]
