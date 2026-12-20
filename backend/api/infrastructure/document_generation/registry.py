"""Реестр рендереров шаблонов документов (расширяемость без правок ядра)."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass, field
from typing import Any

from common.exceptions.errors import AppError

RenderFn = Callable[["RenderRequest"], bytes]

DOCX_MIME = "application/vnd.openxmlformats-officedocument.wordprocessingml.document"
XLSX_MIME = "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
ZIP_MIME = "application/zip"

_TEMPLATE_MIME: dict[str, str] = {
    "builtin.simple_docx": DOCX_MIME,
    "audit.report_word": DOCX_MIME,
    "prescriptions.prescription_word": DOCX_MIME,
    "instructions.instruction_word": DOCX_MIME,
    "instructions.instruction_xlsx": XLSX_MIME,
    "exams.session_word": DOCX_MIME,
    "exams.session_xlsx": XLSX_MIME,
    "chatbot_courses.course_word": DOCX_MIME,
    "chatbot_courses.course_xlsx": XLSX_MIME,
    "plant3d.site_word": DOCX_MIME,
    "plant3d.site_xlsx": XLSX_MIME,
    "equipment.unit_word": DOCX_MIME,
    "equipment.unit_xlsx": XLSX_MIME,
    "document_pack.readme_word": DOCX_MIME,
    "document_pack.section_word": DOCX_MIME,
    "builtin.simple_xlsx": XLSX_MIME,
    "timesheet.t13_xlsx": XLSX_MIME,
    "prescriptions.prescription_xlsx": XLSX_MIME,
    "training.training_journal_xlsx": XLSX_MIME,
    "medical.campaign_word": DOCX_MIME,
    "medical.campaign_xlsx": XLSX_MIME,
    "sout.workplace_word": DOCX_MIME,
    "sout.workplace_xlsx": XLSX_MIME,
    "ppe.issue_word": DOCX_MIME,
    "ppe.issue_xlsx": XLSX_MIME,
    "vaccination.event_word": DOCX_MIME,
    "vaccination.event_xlsx": XLSX_MIME,
    "risk_assessment.card_word": DOCX_MIME,
    "risk_assessment.card_xlsx": XLSX_MIME,
    "document_pack.archive_zip": ZIP_MIME,
}

_TEMPLATE_SUFFIX: dict[str, str] = {
    "builtin.simple_docx": ".docx",
    "audit.report_word": ".docx",
    "prescriptions.prescription_word": ".docx",
    "instructions.instruction_word": ".docx",
    "instructions.instruction_xlsx": ".xlsx",
    "exams.session_word": ".docx",
    "exams.session_xlsx": ".xlsx",
    "chatbot_courses.course_word": ".docx",
    "chatbot_courses.course_xlsx": ".xlsx",
    "plant3d.site_word": ".docx",
    "plant3d.site_xlsx": ".xlsx",
    "equipment.unit_word": ".docx",
    "equipment.unit_xlsx": ".xlsx",
    "document_pack.readme_word": ".docx",
    "document_pack.section_word": ".docx",
    "builtin.simple_xlsx": ".xlsx",
    "timesheet.t13_xlsx": ".xlsx",
    "prescriptions.prescription_xlsx": ".xlsx",
    "training.training_journal_xlsx": ".xlsx",
    "medical.campaign_word": ".docx",
    "medical.campaign_xlsx": ".xlsx",
    "sout.workplace_word": ".docx",
    "sout.workplace_xlsx": ".xlsx",
    "ppe.issue_word": ".docx",
    "ppe.issue_xlsx": ".xlsx",
    "vaccination.event_word": ".docx",
    "vaccination.event_xlsx": ".xlsx",
    "risk_assessment.card_word": ".docx",
    "risk_assessment.card_xlsx": ".xlsx",
    "document_pack.archive_zip": ".zip",
}


@dataclass(frozen=True)
class RenderRequest:
    """Вход рендерера: код шаблона и контекст от application-слоя модуля."""

    template_code: str
    edition_id: str | None = None  # редакция приложения Б (справочники/формы)
    organization_id: str | None = None
    output_format: str | None = None  # docx | xlsx | zip — подсказка для сохранения файла
    context: dict[str, Any] = field(default_factory=dict)


@dataclass(frozen=True)
class RenderedDocument:
    """Результат рендера с метаданными для FileAccessService."""

    template_code: str
    data: bytes
    mime_type: str
    file_suffix: str


def mime_type_for_template(template_code: str) -> str:
    if template_code in _TEMPLATE_MIME:
        return _TEMPLATE_MIME[template_code]
    if template_code.endswith(".xlsx") or template_code.endswith("_xlsx"):
        return XLSX_MIME
    if template_code.endswith(".zip") or "pack" in template_code:
        return ZIP_MIME
    return DOCX_MIME


def file_suffix_for_template(template_code: str) -> str:
    return _TEMPLATE_SUFFIX.get(template_code, ".bin")


def register_template_metadata(template_code: str, *, mime_type: str, suffix: str) -> None:
    code = template_code.strip()
    _TEMPLATE_MIME[code] = mime_type
    _TEMPLATE_SUFFIX[code] = suffix


class TemplateRegistry:
    def __init__(self) -> None:
        self._renderers: dict[str, RenderFn] = {}

    def register(self, template_code: str, renderer: RenderFn) -> None:
        code = template_code.strip()
        if not code:
            raise ValueError("template_code не может быть пустым")
        self._renderers[code] = renderer

    def render(self, request: RenderRequest) -> bytes:
        fn = self._renderers.get(request.template_code)
        if fn is None:
            raise AppError(f"Шаблон документа не зарегистрирован: {request.template_code}")
        return fn(request)


default_registry = TemplateRegistry()


def render_document(
    template_code: str,
    *,
    edition_id: str | None = None,
    organization_id: str | None = None,
    output_format: str | None = None,
    context: dict[str, Any] | None = None,
    registry: TemplateRegistry | None = None,
) -> bytes:
    reg = registry or default_registry
    return reg.render(
        RenderRequest(
            template_code=template_code,
            edition_id=edition_id,
            organization_id=organization_id,
            output_format=output_format,
            context=context or {},
        )
    )


def render_document_with_metadata(
    template_code: str,
    *,
    edition_id: str | None = None,
    organization_id: str | None = None,
    output_format: str | None = None,
    context: dict[str, Any] | None = None,
    registry: TemplateRegistry | None = None,
) -> RenderedDocument:
    data = render_document(
        template_code,
        edition_id=edition_id,
        organization_id=organization_id,
        output_format=output_format,
        context=context,
        registry=registry,
    )
    return RenderedDocument(
        template_code=template_code,
        data=data,
        mime_type=mime_type_for_template(template_code),
        file_suffix=file_suffix_for_template(template_code),
    )
