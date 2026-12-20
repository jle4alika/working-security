"""Импорт СОУТ: stub CSV и маппинг."""

from __future__ import annotations

from infrastructure.importers.sout_csv import (
    load_sout_import_stub_file,
    map_sout_row,
    parse_sout_simple_csv,
)


def test_stub_file_has_rows() -> None:
    stub = load_sout_import_stub_file()
    assert len(stub["rows"]) >= 2
    assert "workplace_number" in stub["columns"]


def test_column_mapping_maps_csv_headers() -> None:
    parsed = parse_sout_simple_csv(
        "workplace_number,title,factor_group,assessment_class\nA-1,Слесарь,2,3\n".encode("utf-8")
    )
    raw = parsed["rows"][0]
    mapped = map_sout_row(
        raw,
        {
            "workplace_number": "workplace_number",
            "title": "title",
            "factor_group": "factor_group",
            "assessment_class": "assessment_class",
        },
    )
    assert mapped["workplace_number"] == "A-1"
    assert mapped["title"] == "Слесарь"
    assert mapped["factor_group"] == "2"
