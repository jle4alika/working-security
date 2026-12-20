from infrastructure.document_generation.registry import (
    DOCX_MIME,
    RenderRequest,
    RenderedDocument,
    TemplateRegistry,
    default_registry,
    file_suffix_for_template,
    mime_type_for_template,
    register_template_metadata,
    render_document,
    render_document_with_metadata,
)
from infrastructure.document_generation.task_enqueue import enqueue_render_document
from infrastructure.document_generation.renderer import (
    bootstrap_builtin_templates,
    render_simple_docx,
)

bootstrap_builtin_templates()

__all__ = [
    "DOCX_MIME",
    "RenderRequest",
    "RenderedDocument",
    "TemplateRegistry",
    "default_registry",
    "enqueue_render_document",
    "file_suffix_for_template",
    "mime_type_for_template",
    "register_template_metadata",
    "render_document",
    "render_document_with_metadata",
    "render_simple_docx",
]
