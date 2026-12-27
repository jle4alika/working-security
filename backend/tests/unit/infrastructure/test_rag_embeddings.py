"""Stub embeddings детерминированы и одной размерности."""

from infrastructure.rag.embeddings import StubEmbedder
from infrastructure.rag.web_search import parse_duckduckgo_html


def test_stub_embedder_same_text_same_vector() -> None:
    embedder = StubEmbedder(dim=16)
    first = embedder.embed(["охрана труда"])
    second = embedder.embed(["охрана труда"])
    other = embedder.embed(["пожарная безопасность"])
    assert first == second
    assert first[0] != other[0]
    assert len(first[0]) == 16


def test_parse_duckduckgo_lite_html() -> None:
    html = """
    <a class="result-link" href="https://example.test/ot">Инструктаж</a>
    <td class="result-snippet">Проводят перед работой</td>
    """
    hits = parse_duckduckgo_html(html, limit=3)
    assert hits
    assert hits[0].url == "https://example.test/ot"
    assert "Инструктаж" in hits[0].title
