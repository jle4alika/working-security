"""Публичная ссылка пульта: срок токена и белый список полей снимка."""

from __future__ import annotations

from datetime import datetime, timedelta
from typing import Any

COCKPIT_SHARE_RESOURCE_TYPE = "cockpit"

_DIRECTION_KEYS = ("value", "status", "weight", "empty_reason")
_PROBLEM_KEYS = ("kind", "count", "severity")
_FEED_EVENT_KEYS = ("occurred_at", "kind")


def share_expires_at(*, now: datetime, ttl_days: int) -> datetime:
    days = ttl_days if ttl_days > 0 else 1
    return now + timedelta(days=days)


def share_token_is_active(*, expires_at: datetime | None, now: datetime) -> bool:
    return not (expires_at and expires_at < now)


def _pick(source: dict[str, Any], keys: tuple[str, ...]) -> dict[str, Any]:
    return {key: source[key] for key in keys if key in source}


def _public_directions(raw: Any) -> dict[str, Any]:
    if not isinstance(raw, dict):
        return {}
    directions: dict[str, Any] = {}
    for code, entry in raw.items():
        if not isinstance(entry, dict):
            continue
        directions[str(code)] = _pick(entry, _DIRECTION_KEYS)
    return directions


def _public_problems(raw: Any) -> list[dict[str, Any]]:
    if not isinstance(raw, list):
        return []
    problems: list[dict[str, Any]] = []
    for item in raw:
        if isinstance(item, dict):
            problems.append(_pick(item, _PROBLEM_KEYS))
    return problems


def _public_feed_events(raw: Any) -> list[dict[str, Any]]:
    if not isinstance(raw, list):
        return []
    events: list[dict[str, Any]] = []
    for item in raw:
        if isinstance(item, dict):
            events.append(_pick(item, _FEED_EVENT_KEYS))
    return events


def public_cockpit_snapshot(
    *,
    organization_id: str,
    organization_name: str,
    expires_at: datetime | None,
    radar: dict[str, Any],
    feed: dict[str, Any],
) -> dict[str, Any]:
    """Краткий снимок radar/feed без ФИО, employee_id и заголовков событий."""
    feed_body: dict[str, Any] = {
        "days": feed.get("days"),
        "events": _public_feed_events(feed.get("events")),
    }
    if feed.get("empty_reason"):
        feed_body["empty_reason"] = feed["empty_reason"]
    return {
        "resource_type": COCKPIT_SHARE_RESOURCE_TYPE,
        "expires_at": expires_at.isoformat() + "Z" if expires_at else None,
        "organization_id": organization_id,
        "organization_name": organization_name,
        "radar": {
            "global_index": radar.get("global_index"),
            "directions": _public_directions(radar.get("directions")),
            "problems": _public_problems(radar.get("problems")),
            "weights_note": radar.get("weights_note"),
        },
        "feed": feed_body,
    }
