"""Расчёты лимита возмещения СФР М17 (упрощённо по ТЗ)."""

from __future__ import annotations

from datetime import date

CALCULATION_MODES = frozenset({"rate_20", "rate_30", "three_year"})
TRANSFER_MODULES = frozenset({"training", "medical", "ppe"})

_MODE_RATES: dict[str, float] = {
    "rate_20": 0.20,
    "rate_30": 0.30,
    "three_year": 0.20,
}


def report_deadline_for_year(fiscal_year: int) -> date:
    return date(fiscal_year + 1, 8, 1)


def calculate_limit_kopecks(*, payroll_fund_kopecks: int, calculation_mode: str) -> int:
    rate = _MODE_RATES.get(calculation_mode, 0.20)
    return int(payroll_fund_kopecks * rate)


def summarize_case(
    *,
    payroll_fund_kopecks: int,
    calculation_mode: str,
    transfer_amounts: list[int],
) -> dict[str, int | bool | str]:
    limit = calculate_limit_kopecks(
        payroll_fund_kopecks=payroll_fund_kopecks,
        calculation_mode=calculation_mode,
    )
    used = sum(transfer_amounts)
    remaining = max(limit - used, 0)
    excess = used > limit
    return {
        "calculated_limit_kopecks": limit,
        "used_amount_kopecks": used,
        "remaining_kopecks": remaining,
        "limit_exceeded": excess,
        "warning": "Превышен лимит возмещения" if excess else "",
    }
