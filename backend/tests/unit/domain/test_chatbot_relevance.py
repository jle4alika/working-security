"""Фильтр ОТ, минимальная длина чанка и дедупликация базы знаний."""

from domain.chatbot.chunking import chunk_text
from domain.chatbot.relevance import (
    clip_text,
    content_fingerprint,
    dedup_chunks,
    filter_hits_by_score,
    is_noisy_law_heading,
    is_relevant,
    is_repealed,
    keep_chunk,
)
from domain.chatbot.ports import KnowledgeHit


def test_relevant_keeps_ot_instruction_text() -> None:
    text = (
        "Вводный инструктаж по охране труда проводят до начала самостоятельной работы. "
        "Работнику выдают СИЗ и объясняют порядок действий при опасной ситуации."
    )
    assert is_relevant("Памятка", text)


def test_relevant_rejects_unrelated_wikipedia_lead() -> None:
    text = (
        "Литва, официальное название Литовская Республика, государство в Северной Европе. "
        "Площадь и население указаны в энциклопедической справке про географию страны."
    )
    assert not is_relevant("Литва", text)


def test_relevant_accepts_labor_code_and_293_fz() -> None:
    assert is_relevant("Трудовой кодекс Российской Федерации", min_chars=12)
    assert is_relevant("Трудовой кодекс Российской Федерации", "Раздел охраны труда. " * 8)
    assert is_relevant("Документ", "Требования 293-ФЗ и правила инструктажа на рабочем месте. " * 4)


def test_repealed_status_detected() -> None:
    assert is_repealed("Утратил силу")
    assert not is_repealed("Действует с изменениями")


def test_noisy_law_heading_skips_drafts_and_amendments() -> None:
    assert is_noisy_law_heading("О проекте федерального закона о внесении изменения")
    assert is_noisy_law_heading("О внесении изменения в Трудовой кодекс Российской Федерации")
    assert not is_noisy_law_heading("Трудовой кодекс Российской Федерации")
    assert not is_relevant(
        "О внесении изменений в статьи 38 и 41 Федерального закона "
        "О страховании вкладов физических лиц в банках Российской Федерации"
    )


def test_keep_chunk_min_length() -> None:
    assert not keep_chunk("коротко")
    assert keep_chunk(
        "Инструктаж по охране труда проводят до начала самостоятельной работы на участке."
    )


def test_chunk_text_then_drop_short_and_duplicate() -> None:
    text = (
        "Инструктаж по охране труда проводят до начала самостоятельной работы на участке.\n"
        "Инструктаж по охране труда проводят до начала самостоятельной работы на участке."
    )
    raw_chunks = chunk_text(text, size=800, overlap=120) + ["СИЗ"]
    chunks = [item for item in raw_chunks if keep_chunk(item)]
    unique = dedup_chunks(chunks)
    assert unique
    assert all(keep_chunk(item) for item in unique)
    assert len(unique) == 1
    assert "СИЗ" not in unique[0]


def test_dedup_chunks_uses_normalized_fingerprint() -> None:
    first = "Инструктаж по охране труда проводят до начала работ."
    second = "Инструктаж  по охране труда проводят до начала работ."
    assert content_fingerprint(first) == content_fingerprint(second)
    assert dedup_chunks([first, second]) == [first]


def test_clip_text_limits_long_norm() -> None:
    text = ("Статья про охрану труда. " * 2000).strip()
    clipped = clip_text(text, limit=400)
    assert len(clipped) <= 400
    assert "охрану труда" in clipped


def test_filter_hits_by_score_drops_noise() -> None:
    hits = [
        KnowledgeHit(content="релевантный фрагмент про инструктаж", score=0.81, metadata={}),
        KnowledgeHit(content="случайный энциклопедический шум", score=0.11, metadata={}),
    ]
    kept = filter_hits_by_score(hits, min_score=0.32)
    assert len(kept) == 1
    assert kept[0].score == 0.81
