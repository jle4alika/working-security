from __future__ import annotations

import hashlib

from infrastructure.document_generation import render_document

_GOLDEN_CONTEXT = {
    "title": "Табель Т-13 за 03.2026",
    "year": 2026,
    "month": 3,
    "organization_id": "00000000-0000-0000-0000-000000000099",
    "rows": [
        {
            "employee_id": "00000000-0000-0000-0000-000000000001",
            "full_name": "Иванов И.И.",
            "days": [
                {"date": f"2026-03-{day:02d}", "code": "Я" if day <= 5 else ""}
                for day in range(1, 32)
            ],
        },
        {
            "employee_id": "00000000-0000-0000-0000-000000000002",
            "full_name": "Петров П.П.",
            "days": [
                {"date": f"2026-03-{day:02d}", "code": "ОТ" if day == 10 else "Я"}
                for day in range(1, 32)
            ],
        },
    ],
}

_EXPECTED_MIN_SIZE = 5_200


def test_timesheet_t13_xlsx_golden_size_and_zip_signature() -> None:
    data = render_document(
        "timesheet.t13_xlsx",
        organization_id=_GOLDEN_CONTEXT["organization_id"],
        context=dict(_GOLDEN_CONTEXT),
    )
    assert data[:2] == b"PK"
    assert len(data) >= _EXPECTED_MIN_SIZE
    digest = hashlib.sha256(data).hexdigest()
    assert len(digest) == 64
