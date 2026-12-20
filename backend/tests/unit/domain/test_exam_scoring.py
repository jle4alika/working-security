"""Оценка экзамена не отдаёт правильный вариант в публичный список."""

from domain.exams.scoring import public_questions, resolve_question_bank, score_answers


def test_demo_bank_public_questions_hide_answers() -> None:
    bank = resolve_question_bank({"bank_code": "demo_ot"}, "Сессия")
    questions = public_questions(bank)
    assert len(questions) == 3
    assert all("correct_option_id" not in question for question in questions)


def test_score_counts_passing_threshold() -> None:
    bank = resolve_question_bank({}, "Сессия")
    passed = score_answers(
        bank,
        [
            ("q_fire_extinguisher", "a"),
            ("q_ppe", "b"),
            ("q_incident", "b"),
        ],
    )
    assert passed["passed"] is True
    assert passed["percent"] == 100

    failed = score_answers(
        bank,
        [
            ("q_fire_extinguisher", "b"),
            ("q_ppe", "a"),
            ("q_incident", "a"),
        ],
    )
    assert failed["passed"] is False
    assert failed["score"] == 0
