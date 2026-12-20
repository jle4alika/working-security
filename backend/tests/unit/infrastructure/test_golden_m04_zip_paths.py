from __future__ import annotations

import io
import zipfile

from infrastructure.document_generation import render_document
from infrastructure.document_generation.bootstrap_db_templates import register_template_from_db_row
from infrastructure.document_generation.document_pack import (
    M04_ARCHIVE_PATH_BY_CODE,
    M04_SECTION_TEMPLATE_CODE,
    expected_m04_archive_paths,
)
from tests.unit.infrastructure.test_document_pack_zip import (
    _full_questionnaire,
    _m04_deliverables_for_zip,
)

_DEMO_ORG_ID = "aaaaaaaa-bbbb-cccc-dddd-eeeeeeee0104"
_README_STORAGE_KEY = "templates/app_b/M04_pack_readme.docx"


def test_expected_m04_archive_paths_matches_deliverable_map() -> None:
    assert expected_m04_archive_paths(include_readme_docx=True) == sorted(
        ["Оглавление.txt", "О пакете.txt", *M04_ARCHIVE_PATH_BY_CODE.values()]
    )
    without_readme = expected_m04_archive_paths(include_readme_docx=False)
    assert M04_ARCHIVE_PATH_BY_CODE["pack_readme_word"] not in without_readme


def test_m04_zip_golden_paths_demo_org_with_readme_template() -> None:
    register_template_from_db_row("document_pack.readme_word", _README_STORAGE_KEY)
    deliverables = _m04_deliverables_for_zip(include_readme=True)
    questionnaire = _full_questionnaire()
    data = render_document(
        "document_pack.archive_zip",
        organization_id=_DEMO_ORG_ID,
        context={
            "deliverables": deliverables,
            "questionnaire": questionnaire,
            "gaps": [],
            "include_readme_docx": True,
            "organization_id": _DEMO_ORG_ID,
            "org_name": questionnaire["general"]["org_name"],
            "inn": questionnaire["general"]["inn"],
            "address": questionnaire["general"]["address"],
            "head_fio": questionnaire["general"]["head_fio"],
            "organization": {
                "id": _DEMO_ORG_ID,
                "name": questionnaire["general"]["org_name"],
                "details": {"inn": questionnaire["general"]["inn"]},
            },
        },
    )
    assert data[:2] == b"PK"
    with zipfile.ZipFile(io.BytesIO(data)) as zf:
        names = sorted(zf.namelist())
        assert names == expected_m04_archive_paths(include_readme_docx=True)
        for path in M04_ARCHIVE_PATH_BY_CODE.values():
            if path.endswith(".docx"):
                assert zf.read(path)[:2] == b"PK", path


def test_m04_section_docx_includes_org_name_from_context() -> None:
    from docx import Document

    path = M04_ARCHIVE_PATH_BY_CODE["section_suot"]
    data = render_document(
        "document_pack.archive_zip",
        organization_id=_DEMO_ORG_ID,
        context={
            "deliverables": [
                {
                    "code": "section_suot",
                    "title": "Раздел СУОТ",
                    "template_code": M04_SECTION_TEMPLATE_CODE,
                }
            ],
            "questionnaire": _full_questionnaire(),
            "gaps": [],
            "include_readme_docx": False,
            "organization": {
                "id": _DEMO_ORG_ID,
                "name": "ООО Ромашка",
                "details": {},
            },
        },
    )
    with zipfile.ZipFile(io.BytesIO(data)) as zf:
        doc = Document(io.BytesIO(zf.read(path)))
        text = "\n".join(p.text for p in doc.paragraphs)
        assert "ООО Ромашка" in text
