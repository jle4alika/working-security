"""Сборка учебного диалога: работнику видны только опубликованные шаги."""

from __future__ import annotations


def step_lines(steps: list) -> str:
    lines: list[str] = []
    for step in steps:
        if isinstance(step, str) and step.strip():
            lines.append(step.strip())
            continue
        if not isinstance(step, dict):
            continue
        text = step.get("text") or step.get("title") or ""
        if isinstance(text, str) and text.strip():
            lines.append(text.strip())
    return "\n".join(lines)


def learner_context(payload: dict | None) -> str:
    """Текст для ответа работнику. Черновики специалиста сюда не входят."""

    data = payload or {}
    steps = data.get("published_steps")
    if not isinstance(steps, list):
        return ""
    return step_lines(steps)


def extend_chat(history: list[dict], *, user_text: str, assistant_text: str) -> list[dict]:
    items = [item for item in history if isinstance(item, dict)]
    cleaned_user = user_text.strip()
    cleaned_assistant = assistant_text.strip()
    if cleaned_user:
        items.append({"role": "user", "text": cleaned_user})
    if cleaned_assistant:
        items.append({"role": "assistant", "text": cleaned_assistant})
    return items[-40:]
