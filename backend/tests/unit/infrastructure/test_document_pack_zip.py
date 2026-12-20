from __future__ import annotations

import io
import zipfile

from docx import Document

from infrastructure.document_generation import render_document
from infrastructure.document_generation.document_pack import (
    M04_ARCHIVE_PATH_BY_CODE,
    M04_SECTION_TEMPLATE_CODE,
    compute_questionnaire_gaps,
)


def _full_questionnaire() -> dict[str, dict]:
    return {
        "general": {
            "org_name": "ООО Ромашка",
            "inn": "7700000000",
            "address": "г. Москва",
            "head_fio": "Иванов И.И.",
        },
        "employees": {"employee_count": "12"},
        "responsible": {
            "ot_specialist_fio": "Петров П.П.",
            "ot_specialist_position": "Специалист по ОТ",
        },
        "dangerous_works": {"_note": "нет опасных работ"},
    }


def _m04_section_deliverable(code: str, title: str | None = None) -> dict[str, str]:
    return {
        "code": code,
        "title": title or code,
        "template_code": M04_SECTION_TEMPLATE_CODE,
    }


def _m04_deliverables_for_zip(*, include_readme: bool = True) -> list[dict[str, str]]:
    items: list[dict[str, str]] = []
    for code, path in M04_ARCHIVE_PATH_BY_CODE.items():
        if code == "pack_readme_word":
            if include_readme:
                items.append(
                    {
                        "code": code,
                        "title": "Титул",
                        "template_code": "document_pack.readme_word",
                    }
                )
            continue
        items.append(_m04_section_deliverable(code))
    return items


def test_compute_questionnaire_gaps_detects_missing_sheet() -> None:
    gaps = compute_questionnaire_gaps({"general": {"org_name": "ООО Ромашка"}})
    assert "лист:employees" in gaps
    assert "лист:responsible" in gaps
    assert "general.inn" in gaps
    assert "general.address" in gaps


def test_compute_questionnaire_gaps_ignores_optional_and_meta_keys() -> None:
    gaps = compute_questionnaire_gaps(_full_questionnaire())
    assert gaps == []


def test_compute_questionnaire_gaps_dangerous_works_empty_sheet_ok() -> None:
    data = _full_questionnaire()
    data["dangerous_works"] = {}
    assert compute_questionnaire_gaps(data) == []


def test_compute_questionnaire_gaps_sorted() -> None:
    gaps = compute_questionnaire_gaps({})
    assert gaps == sorted(gaps)
    assert gaps[0].startswith("лист:")


def test_document_pack_zip_has_toc_and_gap_report() -> None:
    data = render_document(
        "document_pack.archive_zip",
        organization_id="00000000-0000-0000-0000-000000000001",
        context={
            "deliverables": [{"code": "document_pack_zip", "title": "Пакет ZIP"}],
            "gaps": ["general.inn"],
        },
    )
    assert data[:2] == b"PK"
    with zipfile.ZipFile(io.BytesIO(data)) as zf:
        names = set(zf.namelist())
        assert "Оглавление.txt" in names
        assert "О пакете.txt" in names
        assert "general.inn" in zf.read("О пакете.txt").decode("utf-8")


def test_document_pack_zip_includes_normative_section_paths() -> None:
    deliverables = _m04_deliverables_for_zip(include_readme=False)
    data = render_document(
        "document_pack.archive_zip",
        organization_id="00000000-0000-0000-0000-000000000001",
        context={
            "deliverables": deliverables,
            "questionnaire": _full_questionnaire(),
            "gaps": [],
            "include_readme_docx": False,
        },
    )
    with zipfile.ZipFile(io.BytesIO(data)) as zf:
        names = set(zf.namelist())
        for code, path in M04_ARCHIVE_PATH_BY_CODE.items():
            if code == "pack_readme_word":
                continue
            assert path in names, path
            assert zf.read(path)[:2] == b"PK", path


def test_document_pack_zip_section_docx_contains_title_and_gap_hint() -> None:
    path = M04_ARCHIVE_PATH_BY_CODE["section_suot"]
    data = render_document(
        "document_pack.archive_zip",
        organization_id="00000000-0000-0000-0000-000000000001",
        context={
            "deliverables": [_m04_section_deliverable("section_suot", "Раздел СУОТ")],
            "questionnaire": _full_questionnaire(),
            "gaps": ["general.inn"],
            "include_readme_docx": False,
        },
    )
    with zipfile.ZipFile(io.BytesIO(data)) as zf:
        doc = Document(io.BytesIO(zf.read(path)))
        text = "\n".join(p.text for p in doc.paragraphs)
        assert "Раздел СУОТ" in text
        assert "section_suot" in text
        assert "general.inn" in text


def test_document_pack_zip_optional_readme_docx() -> None:
    ctx = {
        "deliverables": [
            {
                "code": "pack_readme_word",
                "title": "Титул",
                "template_code": "document_pack.readme_word",
            },
            _m04_section_deliverable("section_suot", "СУОТ"),
        ],
        "questionnaire": {},
        "gaps": ["general.org_name"],
    }
    path = M04_ARCHIVE_PATH_BY_CODE["pack_readme_word"]

    with_docx = render_document(
        "document_pack.archive_zip",
        organization_id="00000000-0000-0000-0000-000000000001",
        context={**ctx, "include_readme_docx": True},
    )
    without_docx = render_document(
        "document_pack.archive_zip",
        organization_id="00000000-0000-0000-0000-000000000001",
        context={**ctx, "include_readme_docx": False},
    )
    with zipfile.ZipFile(io.BytesIO(with_docx)) as zf:
        assert path in zf.namelist()
        assert zf.read(path)[:2] == b"PK"
        suot = M04_ARCHIVE_PATH_BY_CODE["section_suot"]
        assert zf.read(suot)[:2] == b"PK"
    with zipfile.ZipFile(io.BytesIO(without_docx)) as zf:
        assert path not in zf.namelist()
        assert M04_ARCHIVE_PATH_BY_CODE["section_suot"] in zf.namelist()
