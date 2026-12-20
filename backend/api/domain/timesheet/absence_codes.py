"""Коды явки табеля Т-13 (М07) — блокировка обучения в день неявки."""

from __future__ import annotations

# Отсутствие / неявка: блокирует обучение, инструктажи, медосмотр в этот день (§8.1).
ABSENCE_CODES_BLOCKING_TRAINING = frozenset(
    {
        "Н",  # неявка
        "Б",  # больничный
        "ОТ",  # отпуск
        "ДО",  # отпуск без сохранения
        "Р",  # отпуск по беременности и родам
        "ОЗ",  # отпуск по уходу за ребёнком
        "Г",  # выполнение гособязанностей
    }
)

PRESENCE_SHIFT_CODES = frozenset({"Я", "НН", "С", "К"})


def time_code_blocks_training(time_code: str) -> bool:
    code = (time_code or "").strip().upper()
    return code in ABSENCE_CODES_BLOCKING_TRAINING
