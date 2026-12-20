"""Парсер CSV реестра работников (zup_employees)."""

from __future__ import annotations

from infrastructure.importers.zup_employees import parse_employees_1c


def test_parse_simple_csv_russian_headers() -> None:
    content = ("ФИО,Должность,Табельный номер\n" "Петров Пётр Петрович,Инженер,1001\n").encode(
        "utf-8"
    )
    parsed = parse_employees_1c(content, source_type="excel")
    assert parsed["format"] == "csv"
    assert len(parsed["employees"]) == 1
    emp = parsed["employees"][0]
    assert emp["full_name"] == "Петров Пётр Петрович"
    assert emp["position_title"] == "Инженер"
    assert emp["tab_number"] == "1001"


def test_parse_birth_date_column() -> None:
    content = ("ФИО,Дата рождения\n" "Иванов Иван,1980-01-01\n").encode("utf-8")
    parsed = parse_employees_1c(content, source_type="1c_zup")
    assert parsed["employees"][0]["birth_date"] == "1980-01-01"


def test_parse_empty_content_is_not_fake_success() -> None:
    parsed = parse_employees_1c(b"", source_type="1c_zup")
    assert parsed["employees"] == []
    assert parsed["note"] == "empty"
