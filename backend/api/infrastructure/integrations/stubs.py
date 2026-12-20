"""Заглушки внешних интеграций (§8.2)."""


def parse_timesheet_1c(content: bytes) -> dict:
    return {"rows": [], "note": "stub"}


def parse_fgis_xml(content: bytes) -> dict:
    return {"workplaces": [], "note": "stub"}


def llm_draft(prompt: str) -> str:
    return f"[черновик] {prompt[:200]}"
