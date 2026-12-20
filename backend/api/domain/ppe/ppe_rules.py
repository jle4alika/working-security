from __future__ import annotations

import csv
from datetime import date, timedelta
from functools import lru_cache
from typing import Any

from common.normatives import normatives_file

# Демо-набор ЕТН (767н) для неточного поиска; полная база — через редакции (У).
_ETN_FALLBACK: list[dict[str, str]] = [
    {"code": "etn-111", "title": "Слесарь-ремонтник"},
    {"code": "etn-112", "title": "Электромонтер по ремонту электрооборудования"},
    {"code": "etn-201", "title": "Машинист крана автомобильного"},
    {"code": "etn-305", "title": "Оператор технологических установок"},
]


@lru_cache(maxsize=1)
def _load_etn_demo_csv() -> list[dict[str, str]]:
    path = normatives_file("etn_767n_demo.csv")
    if not path.is_file():
        return list(_ETN_FALLBACK)
    try:
        with path.open(encoding="utf-8", newline="") as fh:
            reader = csv.DictReader(fh)
            rows: list[dict[str, str]] = []
            for row in reader:
                code = str(row.get("code") or "").strip()
                title = str(row.get("title") or "").strip()
                if code and title:
                    rows.append({"code": code, "title": title})
            return rows or list(_ETN_FALLBACK)
    except OSError:
        return list(_ETN_FALLBACK)


ETN_PROFESSIONS: list[dict[str, str]] = _load_etn_demo_csv()


def fuzzy_search_etn(query: str, *, limit: int = 20) -> list[dict[str, str]]:
    q = (query or "").strip().lower()
    if not q:
        return ETN_PROFESSIONS[:limit]
    out: list[dict[str, str]] = []
    for row in ETN_PROFESSIONS:
        title = row["title"].lower()
        code = row["code"].lower()
        if q in title or q in code:
            out.append(row)
    return out[:limit]


def replacement_due_date(issue_date: date, wear_days: int) -> date | None:
    if wear_days <= 0:
        return None
    return issue_date + timedelta(days=wear_days)


def is_replacement_overdue(
    replacement_due_date_val: date | None, on_date: date | None = None
) -> bool:
    if replacement_due_date_val is None:
        return False
    today = on_date or date.today()
    return replacement_due_date_val < today


def ppe_suggestions_from_risk(risk_payload: dict[str, Any]) -> list[dict[str, str]]:
    measures = risk_payload.get("control_measures") or risk_payload.get("ppe_items") or []
    if isinstance(measures, list) and measures:
        out: list[dict[str, str]] = []
        for m in measures:
            if isinstance(m, dict) and m.get("ppe_norm_code"):
                out.append(
                    {
                        "ppe_norm_code": str(m["ppe_norm_code"]),
                        "title": str(m.get("title", m["ppe_norm_code"])),
                    }
                )
        if out:
            return out
    hazard = str(risk_payload.get("hazard_code", ""))
    if hazard:
        return [{"ppe_norm_code": f"ppe-from-{hazard}", "title": f"СИЗ по опасности {hazard}"}]
    return [{"ppe_norm_code": "ppe-generic", "title": "Комплект СИЗ по карте риска"}]
