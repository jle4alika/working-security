"""Выборка небольших страниц HuggingFace datasets-server без пакета datasets."""

from __future__ import annotations

import time
from typing import Any
from urllib.parse import urlencode

import httpx

_DATASETS_SERVER = "https://datasets-server.huggingface.co"
_RETRY_STATUSES = {408, 429, 500, 502, 503, 504}


class HfDatasetsError(RuntimeError):
    """datasets-server недоступен или вернул ошибку."""


def _get_json(path: str, params: dict[str, Any], *, timeout: float = 45.0) -> dict[str, Any]:
    query = urlencode({key: value for key, value in params.items() if value is not None})
    url = f"{_DATASETS_SERVER}{path}?{query}"
    last_error: Exception | None = None
    with httpx.Client(timeout=timeout) as client:
        for attempt in range(4):
            try:
                response = client.get(url)
                if response.status_code in _RETRY_STATUSES and attempt < 3:
                    time.sleep(1.5 * (attempt + 1))
                    continue
                response.raise_for_status()
                payload = response.json()
                if not isinstance(payload, dict):
                    raise HfDatasetsError("datasets-server вернул неожиданный ответ.")
                return payload
            except (httpx.HTTPError, ValueError) as exc:
                last_error = exc
                if attempt >= 3:
                    break
                time.sleep(1.5 * (attempt + 1))
    raise HfDatasetsError(f"Не удалось прочитать {path}: {last_error}") from last_error


def _rows_from_payload(payload: dict[str, Any]) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    for item in payload.get("rows") or []:
        row = item.get("row") if isinstance(item, dict) else None
        if isinstance(row, dict):
            rows.append(row)
    return rows


def fetch_rows(
    dataset: str,
    config: str,
    split: str,
    *,
    limit: int,
    page_size: int = 100,
) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    offset = 0
    page = min(page_size, max(limit, 1))
    while len(rows) < limit:
        payload = _get_json(
            "/rows",
            {
                "dataset": dataset,
                "config": config,
                "split": split,
                "offset": offset,
                "length": min(page, limit - len(rows)),
            },
        )
        batch = _rows_from_payload(payload)
        if not batch:
            break
        rows.extend(batch)
        offset += len(batch)
        if len(batch) < page:
            break
    return rows[:limit]


def filter_rows(
    dataset: str,
    config: str,
    split: str,
    *,
    where: str,
    limit: int,
    page_size: int = 20,
) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    offset = 0
    page = min(page_size, max(limit, 1), 20)
    while len(rows) < limit:
        payload = _get_json(
            "/filter",
            {
                "dataset": dataset,
                "config": config,
                "split": split,
                "where": where,
                "offset": offset,
                "length": min(page, limit - len(rows)),
            },
            timeout=60.0,
        )
        batch = _rows_from_payload(payload)
        if not batch:
            break
        rows.extend(batch)
        offset += len(batch)
        if len(batch) < page:
            break
    return rows[:limit]
