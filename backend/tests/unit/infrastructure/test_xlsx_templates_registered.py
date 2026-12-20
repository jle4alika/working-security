from __future__ import annotations

from infrastructure.document_generation import render_document


def test_timesheet_t13_template_renders_with_demo_rows() -> None:
    data = render_document(
        "timesheet.t13_xlsx",
        context={
            "year": 2026,
            "month": 2,
            "organization_id": "org-demo",
            "rows": [
                {
                    "full_name": "Сидоров",
                    "days": [{"code": "Я"} for _ in range(28)],
                }
            ],
        },
    )
    assert data.startswith(b"PK")
    assert len(data) > 1000


def test_prescription_and_training_journal_xlsx_stubs() -> None:
    rx = render_document(
        "prescriptions.prescription_xlsx",
        organization_id="org-1",
        context={"title": "Тест", "round_id": "r1", "violations": []},
    )
    journal = render_document(
        "training.training_journal_xlsx",
        organization_id="org-1",
        context={"employees": [{"full_name": "А", "position_title": "Б"}]},
    )
    assert rx.startswith(b"PK") and journal.startswith(b"PK")


def test_m13_m16_m17_xlsx_templates_stub() -> None:
    for code, ctx in (
        (
            "incidents.incident_xlsx",
            {"title": "НС", "case_id": "c1", "stages": [{"title": "Этап 1"}]},
        ),
        (
            "ot_plan.annual_xlsx",
            {"title": "План", "plan_year": 2026, "items": [{"title": "М1", "item_status": "open"}]},
        ),
        (
            "sfr.case_xlsx",
            {
                "title": "СФР",
                "fiscal_year": 2026,
                "calculation": {"limit_kopecks": 1, "used_kopecks": 0},
                "transfers": [],
            },
        ),
        (
            "work_permits.permit_xlsx",
            {
                "title": "Наряд",
                "permit_id": "p1",
                "participants": [{"full_name": "Иванов", "role": "executor"}],
            },
        ),
        (
            "curricula.program_xlsx",
            {
                "title": "Программа: Б",
                "program_id": "p1",
                "program_title": "Программа Б",
                "program_type": "b",
                "workflow_status": "draft",
                "total_hours": 16,
                "practice_percent": 25,
                "approval_blockers": [],
            },
        ),
        (
            "curricula.internship_xlsx",
            {
                "title": "Стажировка: слесарь",
                "order_id": "o1",
                "order_title": "Стажировка слесаря",
                "employee_name": "Иванов",
                "required_shifts": 2,
                "status": "open",
            },
        ),
        (
            "medical.campaign_xlsx",
            {
                "title": "Медосмотр",
                "campaign_id": "c1",
                "employees": [{"full_name": "Иванов", "position_title": "Слесарь"}],
            },
        ),
        (
            "sout.workplace_xlsx",
            {
                "title": "СОУТ",
                "workplace_title": "Цех",
                "workplace_number": "1",
                "factor_group": 3,
                "assessment_class": 2,
            },
        ),
        (
            "ppe.issue_xlsx",
            {
                "title": "СИЗ",
                "issue_title": "Перчатки",
                "employee_name": "Иванов",
                "replacement_overdue": False,
            },
        ),
        (
            "vaccination.event_xlsx",
            {
                "title": "Прививка: Грипп",
                "event_id": "e1",
                "employee_name": "Иванов",
                "vaccine_code": "flu",
            },
        ),
        (
            "risk_assessment.card_xlsx",
            {
                "title": "Карта риска: Слесарь",
                "card_id": "r1",
                "position_title": "Слесарь",
                "severity": 3,
                "probability": 2,
                "risk_score": 6,
            },
        ),
        (
            "instructions.instruction_xlsx",
            {"title": "Инструкция", "project_id": "p1", "workflow_status": "draft"},
        ),
        (
            "exams.session_xlsx",
            {"title": "Экзамен", "resource_id": "s1", "resource_title": "ОТ"},
        ),
        (
            "equipment.unit_xlsx",
            {"title": "Кран", "resource_id": "u1", "status": "active"},
        ),
    ):
        data = render_document(code, organization_id="org-1", context=ctx)
        assert data.startswith(b"PK")


def test_m08_m11_m12_word_templates_registered() -> None:
    for code, ctx in (
        ("curricula.program_word", {"title": "Программа", "program_id": "p1"}),
        ("curricula.internship_word", {"title": "Стажировка", "order_id": "o1"}),
        ("medical.campaign_word", {"title": "Медосмотр", "campaign_id": "c1", "employees": []}),
        ("sout.workplace_word", {"title": "СОУТ", "workplace_id": "w1"}),
        ("ppe.issue_word", {"title": "СИЗ", "issue_id": "i1", "replacement_overdue": False}),
        ("vaccination.event_word", {"title": "Прививка", "event_id": "e1"}),
        ("risk_assessment.card_word", {"title": "Риск", "card_id": "r1", "control_measures": []}),
        ("cockpit.summary_word", {"title": "Сводка пульта", "paragraphs": ["Краткая выгрузка."]}),
    ):
        data = render_document(code, organization_id="org-1", context=ctx)
        assert data.startswith(b"PK")
