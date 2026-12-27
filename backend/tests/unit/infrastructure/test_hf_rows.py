"""Клиент datasets-server не ходит в сеть в unit-тестах."""

from infrastructure.rag.hf_rows import _rows_from_payload


def test_rows_from_payload_extracts_row_dicts() -> None:
    payload = {
        "rows": [
            {"row": {"title": "Охрана труда", "text": "Инструктаж"}},
            {"row": "skip"},
            {"not_row": {}},
        ]
    }
    rows = _rows_from_payload(payload)
    assert rows == [{"title": "Охрана труда", "text": "Инструктаж"}]
