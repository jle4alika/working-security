"""Чанкинг русского текста для RAG."""

from domain.chatbot.chunking import chunk_text


def test_chunk_text_empty() -> None:
    assert chunk_text("   ") == []


def test_chunk_text_keeps_short_paragraphs_together() -> None:
    text = "Остановите работу.\nСообщите руководителю."
    chunks = chunk_text(text, size=800, overlap=120)
    assert len(chunks) == 1
    assert "Остановите работу" in chunks[0]
    assert "руководителю" in chunks[0]


def test_chunk_text_splits_long_window_with_overlap() -> None:
    text = "а" * 50
    chunks = chunk_text(text, size=32, overlap=8)
    assert len(chunks) >= 2
    assert all(len(item) <= 32 for item in chunks)
    assert chunks[0][-8:] == chunks[1][:8]


def test_chunk_text_overlap_does_not_drop_tail() -> None:
    text = "Инструктаж по охране труда. " * 40
    chunks = chunk_text(text, size=80, overlap=20)
    assert len(chunks) >= 2
    assert all(item.strip() for item in chunks)
    assert "охране труда" in chunks[0]
