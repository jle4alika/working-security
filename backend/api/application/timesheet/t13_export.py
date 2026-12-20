"""Сборка контекста выгрузки формы Т-13 (без рендера)."""

from __future__ import annotations

import calendar
from datetime import date
from typing import Any
from uuid import UUID


def build_t13_day_rows(
    *,
    year: int,
    month: int,
    employees: list[Any],
    cells_by_key: dict[tuple[UUID, date], Any],
) -> list[dict[str, Any]]:
    last_day = calendar.monthrange(year, month)[1]
    rows: list[dict[str, Any]] = []
    for emp in employees:
        days: list[dict[str, str]] = []
        for day in range(1, last_day + 1):
            d = date(year, month, day)
            cell = cells_by_key.get((emp.id, d))
            days.append(
                {
                    "date": d.isoformat(),
                    "code": cell.time_code if cell else "",
                }
            )
        rows.append(
            {
                "employee_id": str(emp.id),
                "full_name": emp.full_name,
                "days": days,
            }
        )
    return rows


def build_t13_render_context(
    *,
    organization_id: UUID,
    year: int,
    month: int,
    rows: list[dict[str, Any]],
) -> dict[str, Any]:
    return {
        "title": f"Табель Т-13 за {month:02d}.{year}",
        "year": year,
        "month": month,
        "organization_id": str(organization_id),
        "rows": rows,
    }
