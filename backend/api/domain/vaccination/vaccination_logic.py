from __future__ import annotations

from datetime import date, datetime, timedelta
from typing import Any

RECORD_STATUSES = frozenset({"done", "due", "overdue", "refusal", "exemption", "immunity"})


def effective_record_status(
    *,
    record_status: str,
    next_due_date: date | None,
    on_date: date | None = None,
) -> str:
    today = on_date or date.today()
    base = record_status if record_status in RECORD_STATUSES else "due"
    if base in ("refusal", "exemption", "immunity", "done"):
        return base
    if next_due_date is None:
        return base
    if next_due_date < today:
        return "overdue"
    if base == "overdue":
        return "due"
    return base


def _coerce_date(value: Any) -> date | None:
    """Календарь получает и date из модели, и ISO-строку из JSON события."""
    if isinstance(value, datetime):
        return value.date()
    if isinstance(value, date):
        return value
    if isinstance(value, str):
        text = value.strip()
        if not text:
            return None
        try:
            return date.fromisoformat(text[:10])
        except ValueError:
            return None
    return None


def build_month_calendar(
    events: list[dict[str, Any]],
    *,
    year: int,
) -> list[dict[str, Any]]:
    months: list[dict[str, Any]] = []
    for month in range(1, 13):
        month_start = date(year, month, 1)
        if month == 12:
            month_end = date(year, 12, 31)
        else:
            month_end = date(year, month + 1, 1) - timedelta(days=1)
        bucket: list[dict[str, Any]] = []
        for ev in events:
            ev_date = _coerce_date(ev.get("event_date"))
            due_date = _coerce_date(ev.get("next_due_date"))
            hit = False
            if ev_date and month_start <= ev_date <= month_end:
                hit = True
            if due_date and month_start <= due_date <= month_end:
                hit = True
            if hit:
                bucket.append(ev)
        months.append({"month": month, "events": bucket})
    return months
