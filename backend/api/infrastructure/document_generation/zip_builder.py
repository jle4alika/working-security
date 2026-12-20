"""Сборка ZIP-пакета документов (М04)."""

from __future__ import annotations

import io
import zipfile

from infrastructure.document_generation.document_pack import (
    archive_path_for_deliverable,
    build_deliverable_archive_entries,
)
from infrastructure.document_generation.registry import RenderRequest


def build_document_pack_zip(entries: dict[str, bytes]) -> bytes:
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, mode="w", compression=zipfile.ZIP_DEFLATED) as zf:
        for name, data in entries.items():
            zf.writestr(name, data)
    return buf.getvalue()


def _render_document_pack_zip(request: RenderRequest) -> bytes:
    ctx = request.context
    files: dict[str, bytes] = {}

    deliverables = ctx.get("deliverables") or []
    questionnaire = ctx.get("questionnaire") or {}
    if not isinstance(questionnaire, dict):
        questionnaire = {}

    gaps = ctx.get("gaps") or []
    if not isinstance(gaps, list):
        gaps = []
    org = str(request.organization_id or ctx.get("organization_id", ""))
    pack_title = str(ctx.get("title", "Пакет документов организации"))
    include_readme = bool(ctx.get("include_readme_docx", True))

    if isinstance(deliverables, list) and deliverables:
        lines = ["Оглавление пакета документов", ""]
        for item in deliverables:
            if not isinstance(item, dict):
                continue
            code = str(item.get("code", "")).strip()
            title = item.get("title") or code
            path = archive_path_for_deliverable(code)
            if path:
                lines.append(f"- {title} → {path}")
            elif code not in ("document_pack_zip",):
                lines.append(f"- {title}")
        files["Оглавление.txt"] = "\n".join(lines).encode("utf-8")
        organization = ctx.get("organization")
        if not isinstance(organization, dict):
            organization = None
        files.update(
            build_deliverable_archive_entries(
                deliverables=deliverables,
                questionnaire=questionnaire,
                organization_id=org,
                gaps=gaps,
                include_readme_docx=include_readme,
                pack_title=pack_title,
                organization=organization,
            )
        )

    about = ["О пакете", ""]
    if isinstance(gaps, list) and gaps:
        about.append("Незаполненные поля (пробелы):")
        about.extend(f"- {gap}" for gap in gaps)
    else:
        about.append("Обязательные пробелы анкеты не обнаружены.")
    files["О пакете.txt"] = "\n".join(about).encode("utf-8")

    for item in ctx.get("files", []):
        if not isinstance(item, dict):
            continue
        name = str(item.get("name", "file.bin"))
        content = item.get("content")
        if isinstance(content, str):
            files[name] = content.encode("utf-8")
        elif isinstance(content, (bytes, bytearray)):
            files[name] = bytes(content)

    if len(files) <= 2 and not ctx.get("files"):
        org = request.organization_id or ctx.get("organization_id", "")
        files["README.txt"] = f"Пакет документов организации {org}\n".encode()
    return build_document_pack_zip(files)
