"""Банк вопросов и подсчёт попытки. Правильные ответы не покидают этот модуль."""

from __future__ import annotations

DEMO_QUESTION_BANK = {
    "code": "demo_ot",
    "title": "Демо-банк: охрана труда",
    "passing_percent": 70,
    "questions": [
        {
            "id": "q_fire_extinguisher",
            "text": "Что нужно сделать при обнаружении возгорания?",
            "options": [
                {"id": "a", "text": "Сообщить руководителю и вызвать пожарную охрану"},
                {"id": "b", "text": "Продолжить работу до конца смены"},
                {"id": "c", "text": "Открыть все окна и ждать"},
            ],
            "correct_option_id": "a",
        },
        {
            "id": "q_ppe",
            "text": "Когда работник обязан применять СИЗ?",
            "options": [
                {"id": "a", "text": "Только при проверке"},
                {"id": "b", "text": "Когда СИЗ предусмотрены условиями работы и инструкциями"},
                {"id": "c", "text": "По личному желанию"},
            ],
            "correct_option_id": "b",
        },
        {
            "id": "q_incident",
            "text": "Кому нужно сообщить о несчастном случае на рабочем месте?",
            "options": [
                {"id": "a", "text": "Только коллегам"},
                {"id": "b", "text": "Непосредственному руководителю или ответственному лицу"},
                {"id": "c", "text": "Никому, если травма кажется лёгкой"},
            ],
            "correct_option_id": "b",
        },
    ],
}


def resolve_question_bank(payload: dict | None, session_title: str) -> dict:
    """Банк сессии, либо серверный демо-банк по коду `demo_ot`."""

    data = payload or {}
    bank = data.get("question_bank")
    if isinstance(bank, dict) and isinstance(bank.get("questions"), list) and bank["questions"]:
        return bank
    questions = data.get("questions")
    if isinstance(questions, list) and questions:
        return {
            "code": data.get("bank_code") or "session_questions",
            "title": data.get("bank_title") or session_title,
            "passing_percent": data.get("passing_percent", 70),
            "questions": questions,
        }
    if data.get("bank_code") in (None, "", DEMO_QUESTION_BANK["code"]):
        return DEMO_QUESTION_BANK
    return DEMO_QUESTION_BANK


def question_id(raw: dict, index: int) -> str:
    value = raw.get("id") or raw.get("code") or f"q{index + 1}"
    return str(value)


def public_questions(bank: dict) -> list[dict]:
    """Вопросы для работника: без правильного варианта."""

    questions: list[dict] = []
    for index, raw in enumerate(bank.get("questions") or []):
        if not isinstance(raw, dict):
            continue
        options = raw.get("options") or []
        public_options = [
            {"id": str(option.get("id")), "text": str(option.get("text") or "")}
            for option in options
            if isinstance(option, dict) and option.get("id") is not None
        ]
        if not public_options:
            continue
        questions.append(
            {
                "id": question_id(raw, index),
                "text": str(raw.get("text") or raw.get("title") or ""),
                "options": public_options,
            }
        )
    return questions


def _correct_option_id(raw: dict) -> str | None:
    if raw.get("correct_option_id") is not None:
        return str(raw["correct_option_id"])
    correct_ids = raw.get("correct_option_ids")
    if isinstance(correct_ids, list) and correct_ids:
        return str(correct_ids[0])
    return None


def score_answers(bank: dict, answers: list[tuple[str, str]]) -> dict:
    by_question = {question_id_: option_id for question_id_, option_id in answers}
    details: list[dict] = []
    correct_count = 0
    total = 0

    for index, raw in enumerate(bank.get("questions") or []):
        if not isinstance(raw, dict):
            continue
        current_id = question_id(raw, index)
        correct_option_id = _correct_option_id(raw)
        if correct_option_id is None:
            continue
        selected_option_id = by_question.get(current_id)
        is_correct = selected_option_id == correct_option_id
        total += 1
        correct_count += int(is_correct)
        details.append(
            {
                "question_id": current_id,
                "selected_option_id": selected_option_id,
                "correct": is_correct,
            }
        )

    if total == 0:
        raise ValueError("В экзамене нет вопросов для проверки")

    passing_percent = int(bank.get("passing_percent") or 70)
    percent = round(correct_count * 100 / total)
    return {
        "score": correct_count,
        "total": total,
        "percent": percent,
        "passing_percent": passing_percent,
        "passed": percent >= passing_percent,
        "details": details,
    }
