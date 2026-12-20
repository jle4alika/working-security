"""Парсер импорта чек-листа М01."""

from __future__ import annotations

from uuid import uuid4

import pytest

from infrastructure.importers.audit_checklist import (
    ChecklistImportError,
    parse_checklist_csv_bytes,
    parse_checklist_json_bytes,
)


def test_parse_json_items_array() -> None:
    edition_id = uuid4()
    payload = (
        b'[{"text":"A","industry_block":"office","edition_id":"'
        + str(edition_id).encode()
        + b'","penalties":{"dl":1}}]'
    )
    rows = parse_checklist_json_bytes(payload)
    assert len(rows) == 1
    assert rows[0].text == "A"
    assert rows[0].edition_id == edition_id
    assert rows[0].penalties == {"dl": 1}


def test_parse_json_wrapper_items() -> None:
    rows = parse_checklist_json_bytes(b'{"items":[{"text":"B"}]}')
    assert rows[0].text == "B"


def test_parse_csv_with_penalties_json() -> None:
    csv_body = b"text,industry_block,penalties\nLine1,trans,'{\"dl\":2}'\n"
    rows = parse_checklist_csv_bytes(csv_body)
    assert rows[0].industry_block == "trans"
    assert rows[0].penalties == {"dl": 2}


def test_parse_json_rejects_empty_text() -> None:
    with pytest.raises(ChecklistImportError):
        parse_checklist_json_bytes(b'[{"text":""}]')


def test_default_edition_applied() -> None:
    default = uuid4()
    rows = parse_checklist_json_bytes(b'[{"text":"x"}]', default_edition_id=default)
    assert rows[0].edition_id == default
