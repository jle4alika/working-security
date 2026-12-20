"""Проверка демо-JSON пайплайна. Нормативное содержимое заказчика сюда не подставляется."""

from __future__ import annotations

from typing import Any


def _error(row: int, field: str, message: str) -> dict[str, Any]:
    return {"row": row, "field": field, "message": message}


def validate_employees_payload(payload: Any) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    errors: list[dict[str, Any]] = []
    if not isinstance(payload, dict):
        return [_error(0, "file", "Ожидается JSON-объект")], {"row_count": 0}
    rows = payload.get("employees")
    if not isinstance(rows, list) or not rows:
        return [_error(0, "employees", "Нужен непустой массив employees")], {"row_count": 0}
    for index, row in enumerate(rows, start=1):
        if not isinstance(row, dict):
            errors.append(_error(index, "employees", "Строка должна быть объектом"))
            continue
        name = str(row.get("full_name") or "").strip()
        if not name:
            errors.append(_error(index, "full_name", "Обязательное поле full_name"))
    return errors, {"row_count": len(rows), "demo": bool(payload.get("demo"))}


def validate_exam_questions_payload(payload: Any) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    errors: list[dict[str, Any]] = []
    if not isinstance(payload, dict):
        return [_error(0, "file", "Ожидается JSON-объект")], {"row_count": 0}
    rows = payload.get("questions")
    if not isinstance(rows, list) or not rows:
        return [_error(0, "questions", "Нужен непустой массив questions")], {"row_count": 0}
    for index, row in enumerate(rows, start=1):
        if not isinstance(row, dict):
            errors.append(_error(index, "questions", "Строка должна быть объектом"))
            continue
        if not str(row.get("id") or "").strip():
            errors.append(_error(index, "id", "Обязательное поле id"))
        if not str(row.get("text") or "").strip():
            errors.append(_error(index, "text", "Обязательное поле text"))
        options = row.get("options")
        option_ids: set[str] = set()
        if not isinstance(options, list) or len(options) < 2:
            errors.append(_error(index, "options", "Нужно не меньше двух вариантов"))
        else:
            for option in options:
                if not isinstance(option, dict) or not str(option.get("id") or "").strip():
                    errors.append(_error(index, "options", "У варианта должен быть id"))
                    continue
                option_ids.add(str(option["id"]).strip())
        correct = str(row.get("correct_option_id") or "").strip()
        if not correct:
            errors.append(_error(index, "correct_option_id", "Обязательное поле correct_option_id"))
        elif option_ids and correct not in option_ids:
            errors.append(
                _error(
                    index, "correct_option_id", "correct_option_id должен совпадать с id варианта"
                )
            )
    return errors, {"row_count": len(rows), "demo": bool(payload.get("demo"))}


def validate_demo_payload(kind: str, payload: Any) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    if kind == "appendix_g_employees":
        return validate_employees_payload(payload)
    if kind == "appendix_g_exam_questions":
        return validate_exam_questions_payload(payload)
    return (
        [
            _error(
                0,
                "kind",
                "Парсер для этого kind подключается после утверждённых схем заказчика",
            )
        ],
        {"row_count": 0, "parser": "pending_customer_schema"},
    )
