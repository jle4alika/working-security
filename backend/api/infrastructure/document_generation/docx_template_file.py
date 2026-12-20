"""Рендер DOCX из файла шаблона на диске + подстановка плейсхолдеров."""

from __future__ import annotations

import io
import re
from collections.abc import Callable, Iterable
from pathlib import Path

from docx import Document

from infrastructure.document_generation.registry import RenderRequest

_PLACEHOLDER = re.compile(r"\{\{\s*([a-zA-Z0-9_.]+)\s*\}\}")


def _lookup_context_value(context: dict, key: str) -> str:
    parts = key.split(".")
    cur: object = context
    for part in parts:
        if not isinstance(cur, dict) or part not in cur:
            return ""
        cur = cur[part]
    if cur is None:
        return ""
    return str(cur)


def substitute_placeholders(text: str, context: dict) -> str:
    def repl(match: re.Match[str]) -> str:
        return _lookup_context_value(context, match.group(1))

    return _PLACEHOLDER.sub(repl, text)


def _apply_placeholders_to_document(doc: Document, context: dict) -> None:
    for paragraph in doc.paragraphs:
        if "{{" in paragraph.text:
            paragraph.text = substitute_placeholders(paragraph.text, context)
    for table in doc.tables:
        for row in table.rows:
            for cell in row.cells:
                for paragraph in cell.paragraphs:
                    if "{{" in paragraph.text:
                        paragraph.text = substitute_placeholders(paragraph.text, context)


def append_sections(
    doc: Document,
    sections: Iterable[tuple[str, int]],
) -> None:
    """Добавляет блоки: level 1 — heading, 0 — абзац, 2 — подзаголовок."""
    for text, level in sections:
        if level == 1:
            doc.add_heading(text, level=1)
        elif level == 2:
            doc.add_heading(text, level=2)
        else:
            doc.add_paragraph(text)


def document_to_bytes(doc: Document) -> bytes:
    buf = io.BytesIO()
    doc.save(buf)
    return buf.getvalue()


def render_docx_from_template_file(
    path: Path,
    request: RenderRequest,
    *,
    extra_sections: Callable[[RenderRequest], list[tuple[str, int]]] | None = None,
) -> bytes:
    doc = Document(str(path))
    ctx = dict(request.context)
    ctx.setdefault("organization_id", request.organization_id or "")
    _apply_placeholders_to_document(doc, ctx)
    if extra_sections is not None:
        append_sections(doc, extra_sections(request))
    return document_to_bytes(doc)
