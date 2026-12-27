"""Фильтр, нормализация и дедупликация текстов для базы знаний М20."""

from __future__ import annotations

import hashlib
import re

# Стемы и устойчивые фразы ОТ / трудового права. Короткие слова вроде «труд»
# специально не берём: они ловят «сотрудничество» и бытовой текст.
OT_KEYWORDS: tuple[str, ...] = (
    "охран",
    "охрана труда",
    "охране труда",
    "инструктаж",
    "сиз",
    "средств индивидуальной защиты",
    "специальной оценке",
    "специальная оценка",
    "соут",
    "несчастн",
    "профзаболев",
    "профессиональн риск",
    "профриск",
    "оценк риск",
    "промышленн безопасн",
    "пожарн",
    "электробезопасн",
    "наряд-допуск",
    "наряд допуск",
    "трудовой кодекс",
    "трудового кодекса",
    "тк рф",
    "293-фз",
    "минтруд",
    "роструд",
    "вредн услов",
    "опасн услов",
    "условиях труда",
    "условия труда",
    "микротравм",
    "спецодежд",
    "спецобув",
)

_SPACE = re.compile(r"\s+")
_NON_ALNUM = re.compile(r"[^0-9a-zа-яё]+", re.IGNORECASE)

MIN_DOC_CHARS = 80
MIN_CHUNK_CHARS = 80
MAX_DOC_CHARS = 16000


def normalize_text(text: str) -> str:
    return _SPACE.sub(" ", (text or "").replace("\r\n", "\n")).strip()


def fold_text(text: str) -> str:
    return normalize_text(text).lower().replace("ё", "е")


def is_relevant(*parts: str, min_chars: int = MIN_DOC_CHARS) -> bool:
    blob = fold_text("\n".join(part for part in parts if part))
    if len(blob) < max(min_chars, 1):
        return False
    return any(keyword in blob for keyword in OT_KEYWORDS)


def is_noisy_law_heading(heading: str) -> bool:
    folded = fold_text(heading)
    return folded.startswith("о проекте") or "о внесении изменен" in folded


def is_repealed(status: str) -> bool:
    folded = fold_text(status)
    return "утратил силу" in folded or folded.startswith("утратил")


def clip_text(text: str, *, limit: int = MAX_DOC_CHARS) -> str:
    cleaned = (text or "").strip()
    if limit <= 0 or len(cleaned) <= limit:
        return cleaned
    cut = cleaned[:limit]
    split_at = max(cut.rfind("\n"), cut.rfind(". "))
    if split_at >= limit // 2:
        return cut[: split_at + 1].strip()
    return cut.strip()


def content_fingerprint(text: str) -> str:
    folded = _NON_ALNUM.sub("", fold_text(text))
    return hashlib.sha256(folded.encode("utf-8")).hexdigest()


def dedup_chunks(chunks: list[str], seen: set[str] | None = None) -> list[str]:
    known = seen if seen is not None else set()
    unique: list[str] = []
    for chunk in chunks:
        key = content_fingerprint(chunk)
        if not key or key in known:
            continue
        known.add(key)
        unique.append(chunk)
    return unique


def keep_chunk(text: str, *, min_length: int = MIN_CHUNK_CHARS) -> bool:
    return len(normalize_text(text)) >= max(min_length, 1)


def filter_hits_by_score(hits: list, *, min_score: float) -> list:
    if min_score <= 0:
        return list(hits)
    kept = []
    for hit in hits:
        score = float(getattr(hit, "score", 0.0) or 0.0)
        if score >= min_score:
            kept.append(hit)
    return kept
