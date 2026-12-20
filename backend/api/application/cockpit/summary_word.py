"""Контекст краткой Word-сводки пульта из уже собранного summary."""

from __future__ import annotations

from typing import Any

_BRIEF_NOTE = "Краткая выгрузка. Это не полный макет приложения Б."


def build_cockpit_summary_word_context(summary: dict[str, Any]) -> dict[str, Any]:
    paragraphs = [_BRIEF_NOTE]
    index = summary.get("global_index")
    paragraphs.append(f"Глобальный индекс: {index if index is not None else 'нет данных'}")
    directions = summary.get("directions") or {}
    if isinstance(directions, dict):
        for code, entry in directions.items():
            if not isinstance(entry, dict):
                continue
            value = entry.get("value")
            status = entry.get("status") or "no_data"
            shown = value if value is not None else "нет данных"
            paragraphs.append(f"Направление {code}: {shown} ({status})")
    tasks = summary.get("tasks") or []
    paragraphs.append(f"Задач в очереди: {len(tasks) if isinstance(tasks, list) else 0}")
    if isinstance(tasks, list):
        for task in tasks[:20]:
            if not isinstance(task, dict):
                continue
            title = str(task.get("title") or task.get("kind") or "задача")
            paragraphs.append(f"Дело: {title}")
    paragraphs.append("Ссылка для руководителя в этой выгрузке не формируется.")
    return {"title": "Сводка пульта специалиста", "paragraphs": paragraphs}
