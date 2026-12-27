"""Чтение YAML-шаблонов промптов из репозитория."""

from __future__ import annotations

from pathlib import Path

import yaml

from domain.chatbot.ports import PromptTemplate

_PROMPTS_DIR = Path(__file__).resolve().parents[2] / "data" / "agent_prompts"


def load_prompt_yaml(code: str) -> PromptTemplate | None:
    path = _PROMPTS_DIR / f"{code}.yaml"
    if not path.is_file():
        return None
    data = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
    prompt = str(data.get("system_prompt") or "").strip()
    if not prompt:
        return None
    return PromptTemplate(
        code=str(data.get("code") or code),
        system_prompt=prompt,
        version=str(data.get("version") or "1"),
    )
