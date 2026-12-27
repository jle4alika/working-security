"""Разбиение русского текста на перекрывающиеся фрагменты для RAG."""

from __future__ import annotations


def chunk_text(text: str, *, size: int = 800, overlap: int = 120) -> list[str]:
    """Режет текст по абзацам, длинные куски — скользящим окном."""

    cleaned = (text or "").strip()
    if not cleaned:
        return []
    if size < 32:
        size = 32
    if overlap < 0:
        overlap = 0
    if overlap >= size:
        overlap = size // 4

    paragraphs = [
        part.strip() for part in cleaned.replace("\r\n", "\n").split("\n") if part.strip()
    ]
    if not paragraphs:
        paragraphs = [cleaned]

    chunks: list[str] = []
    buf = ""
    for para in paragraphs:
        candidate = f"{buf}\n{para}".strip() if buf else para
        if len(candidate) <= size:
            buf = candidate
            continue
        if buf:
            chunks.append(buf)
        if len(para) <= size:
            buf = para
            continue
        chunks.extend(_window(para, size=size, overlap=overlap))
        buf = ""
    if buf:
        chunks.append(buf)
    return chunks


def _window(text: str, *, size: int, overlap: int) -> list[str]:
    step = max(size - overlap, 1)
    parts: list[str] = []
    start = 0
    while start < len(text):
        piece = text[start : start + size].strip()
        if piece:
            parts.append(piece)
        if start + size >= len(text):
            break
        start += step
    return parts
