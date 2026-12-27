"""Публичный поиск DuckDuckGo HTML/lite без ключа."""

from __future__ import annotations

from html.parser import HTMLParser
from urllib.parse import parse_qs, unquote, urlparse

import httpx

from core.config import settings
from domain.chatbot.ports import AbstractWebSearch, WebHit

_USER_AGENT = "WorkingSecurityBot/1.0 (учебный поиск ОТ; +https://localhost)"


class _LiteParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.hits: list[WebHit] = []
        self._href = ""
        self._title: list[str] = []
        self._snippet: list[str] = []
        self._in_link = False
        self._in_snippet = False

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        mapping = {key: value or "" for key, value in attrs}
        css = mapping.get("class", "")
        if tag == "a" and ("result-link" in css or "result__a" in css):
            self._href = mapping.get("href", "")
            self._title = []
            self._in_link = True
        if tag in {"td", "a", "span"} and ("result-snippet" in css or "result__snippet" in css):
            self._in_snippet = True
            self._snippet = []

    def handle_endtag(self, tag: str) -> None:
        if tag == "a" and self._in_link:
            title = " ".join(self._title).strip()
            url = _unwrap_ddg(self._href)
            if title and url:
                self.hits.append(WebHit(title=title, url=url, snippet=""))
            self._in_link = False
        if self._in_snippet and tag in {"td", "a", "span", "div"}:
            snippet = " ".join(self._snippet).strip()
            if snippet and self.hits and not self.hits[-1].snippet:
                last = self.hits[-1]
                self.hits[-1] = WebHit(title=last.title, url=last.url, snippet=snippet)
            self._in_snippet = False

    def handle_data(self, data: str) -> None:
        if self._in_link:
            self._title.append(data.strip())
        if self._in_snippet:
            self._snippet.append(data.strip())


def _unwrap_ddg(href: str) -> str:
    if not href:
        return ""
    parsed = urlparse(href)
    if "duckduckgo.com" in parsed.netloc and parsed.path.startswith("/l/"):
        target = parse_qs(parsed.query).get("uddg", [""])[0]
        return unquote(target)
    if href.startswith("//"):
        return "https:" + href
    return href


def parse_duckduckgo_html(html: str, *, limit: int = 5) -> list[WebHit]:
    parser = _LiteParser()
    parser.feed(html or "")
    unique: list[WebHit] = []
    seen: set[str] = set()
    for hit in parser.hits:
        if hit.url in seen:
            continue
        seen.add(hit.url)
        unique.append(hit)
        if len(unique) >= limit:
            break
    return unique


class DuckDuckGoSearch(AbstractWebSearch):
    def search(self, query: str, *, limit: int = 5) -> list[WebHit]:
        q = query.strip()
        if not q:
            return []
        try:
            with httpx.Client(timeout=8.0, follow_redirects=True) as client:
                response = client.get(
                    "https://lite.duckduckgo.com/lite/",
                    params={"q": q},
                    headers={"User-Agent": _USER_AGENT},
                )
                response.raise_for_status()
                hits = parse_duckduckgo_html(response.text, limit=limit)
                if hits:
                    return hits
                fallback = client.get(
                    "https://html.duckduckgo.com/html/",
                    params={"q": q},
                    headers={"User-Agent": _USER_AGENT},
                )
                fallback.raise_for_status()
                return parse_duckduckgo_html(fallback.text, limit=limit)
        except httpx.HTTPError:
            return []


class DisabledWebSearch(AbstractWebSearch):
    def search(self, query: str, *, limit: int = 5) -> list[WebHit]:
        del query, limit
        return []


def get_web_search() -> AbstractWebSearch:
    if settings.WEB_SEARCH_ENABLED:
        return DuckDuckGoSearch()
    return DisabledWebSearch()
