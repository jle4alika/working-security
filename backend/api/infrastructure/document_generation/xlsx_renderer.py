"""Excel-рендер (openpyxl): простые таблицы и форма Т-13."""

from __future__ import annotations

import calendar
import io
from typing import Any

from openpyxl import Workbook
from openpyxl.styles import Font
from openpyxl.utils import get_column_letter

from infrastructure.document_generation.registry import RenderRequest

_INVALID_SHEET_CHARS = str.maketrans({ch: " " for ch in r"\/*?:[]"})


def _sheet_title(title: str) -> str:
    cleaned = (title or "Sheet").translate(_INVALID_SHEET_CHARS).strip() or "Sheet"
    return cleaned[:31]


def render_simple_xlsx(title: str, rows: list[list[str]]) -> bytes:
    wb = Workbook()
    ws = wb.active
    if ws is None:
        ws = wb.create_sheet()
    ws.title = _sheet_title(title)
    ws.append([title])
    for row in rows:
        ws.append(row)
    buf = io.BytesIO()
    wb.save(buf)
    return buf.getvalue()


def render_t13_xlsx(context: dict[str, Any]) -> bytes:
    year = int(context.get("year", 2000))
    month = int(context.get("month", 1))
    title = str(context.get("title", f"Табель Т-13 {month:02d}.{year}"))
    org = str(context.get("organization_id", ""))
    raw_rows = context.get("rows") or []
    last_day = calendar.monthrange(year, month)[1]

    wb = Workbook()
    ws = wb.active
    if ws is None:
        ws = wb.create_sheet(title="Т-13")
    ws.title = "Т-13"

    header_font = Font(bold=True)
    ws.append([title])
    ws["A1"].font = header_font
    ws.append([f"Организация: {org}", f"Период: {month:02d}.{year}"])
    ws.append([])

    day_headers = [str(d) for d in range(1, last_day + 1)]
    ws.append(["№", "ФИО", *day_headers])
    for cell in ws[4]:
        cell.font = header_font

    for idx, row in enumerate(raw_rows, start=1):
        if not isinstance(row, dict):
            continue
        name = str(row.get("full_name", ""))
        days = row.get("days") or []
        codes: list[str] = []
        if isinstance(days, list):
            for day in days:
                if isinstance(day, dict):
                    codes.append(str(day.get("code", "")))
                else:
                    codes.append("")
        while len(codes) < last_day:
            codes.append("")
        ws.append([idx, name, *codes[:last_day]])

    ws.column_dimensions["A"].width = 5
    ws.column_dimensions["B"].width = 28
    for col in range(3, last_day + 3):
        letter = get_column_letter(col)
        ws.column_dimensions[letter].width = 4

    buf = io.BytesIO()
    wb.save(buf)
    return buf.getvalue()


def _render_builtin_xlsx(request: RenderRequest) -> bytes:
    ctx = request.context
    title = str(ctx.get("title", "Таблица"))
    if ctx.get("year") is not None and ctx.get("month") is not None and "rows" in ctx:
        first = (ctx.get("rows") or [None])[0]
        if isinstance(first, dict) and "days" in first:
            return render_t13_xlsx(ctx)
    raw_rows = ctx.get("rows", [])
    rows: list[list[str]] = []
    for row in raw_rows:
        if isinstance(row, (list, tuple)):
            rows.append([str(cell) for cell in row])
        elif isinstance(row, dict):
            rows.append([str(row.get("full_name", "")), str(row.get("employee_id", ""))])
        else:
            rows.append([str(row)])
    if not rows:
        rows = [["Нет данных"]]
    return render_simple_xlsx(title, rows)


def _render_timesheet_t13_xlsx(request: RenderRequest) -> bytes:
    return render_t13_xlsx(request.context)


def _render_prescription_xlsx(request: RenderRequest) -> bytes:
    ctx = request.context
    title = str(ctx.get("title", "Предписание (сводка)"))
    org = request.organization_id or ctx.get("organization_id", "")
    header = [["Организация", str(org)], ["Обход", str(ctx.get("round_id", ""))]]
    table_rows: list[list[str]] = [["№", "Подразделение", "Мера", "Срок"]]
    violations = ctx.get("violations") or []
    if isinstance(violations, list):
        for idx, item in enumerate(violations, start=1):
            if not isinstance(item, dict):
                table_rows.append([str(idx), "", str(item), ""])
                continue
            table_rows.append(
                [
                    str(idx),
                    str(item.get("department_name", "")),
                    str(item.get("measure", "")),
                    str(item.get("due_date", "")),
                ]
            )
    if len(table_rows) == 1:
        table_rows.append(["—", "", "Нарушений нет", ""])
    return render_simple_xlsx(title, header + [[]] + table_rows)


def _render_work_permit_xlsx(request: RenderRequest) -> bytes:
    ctx = request.context
    title = str(ctx.get("title", "Наряд-допуск (сводка)"))
    org = request.organization_id or ctx.get("organization_id", "")
    header = [
        ["Организация", str(org)],
        ["Наряд", str(ctx.get("permit_id", ""))],
        ["Вид работ", str(ctx.get("template_kind", ""))],
        ["Статус", str(ctx.get("workflow_status", ""))],
        ["С", str(ctx.get("valid_from", ""))],
        ["По", str(ctx.get("valid_until", ""))],
    ]
    table_rows: list[list[str]] = [["№", "Участник", "Роль", "Обучение", "Медосмотр", "СИЗ"]]
    participants = ctx.get("participants") or []
    if isinstance(participants, list):
        for idx, item in enumerate(participants, start=1):
            if not isinstance(item, dict):
                table_rows.append([str(idx), str(item), "", "", "", ""])
                continue

            def _flag(v: object) -> str:
                if v is None:
                    return ""
                return "да" if v else "нет"

            table_rows.append(
                [
                    str(idx),
                    str(item.get("full_name", "")),
                    str(item.get("role", "")),
                    _flag(item.get("training_ok")),
                    _flag(item.get("medical_ok")),
                    _flag(item.get("ppe_ok")),
                ]
            )
    if len(table_rows) == 1:
        table_rows.append(["—", "Участники не указаны", "", "", "", ""])
    return render_simple_xlsx(title, header + [[]] + table_rows)


_BRIEF_EXPORT_NOTE = "Краткая выгрузка. Это не полный макет приложения Б."


def _render_curriculum_program_xlsx(request: RenderRequest) -> bytes:
    ctx = request.context
    title = str(ctx.get("title", "Программа (сводка)"))
    org = request.organization_id or ctx.get("organization_id", "")
    blockers = ctx.get("approval_blockers") or []
    blocker_line = "; ".join(str(x) for x in blockers) if blockers else ""
    header = [
        [_BRIEF_EXPORT_NOTE],
        ["Организация", str(org)],
        ["Программа", str(ctx.get("program_id", ""))],
    ]
    table_rows = [
        ["№", "Название", "Вид", "Статус", "Часы", "Практика, %", "Замечания"],
        [
            "1",
            str(ctx.get("program_title", ctx.get("title", ""))),
            str(ctx.get("program_type", "")),
            str(ctx.get("workflow_status", "")),
            str(ctx.get("total_hours", "")),
            str(ctx.get("practice_percent", "")),
            blocker_line,
        ],
    ]
    return render_simple_xlsx(title, header + [[]] + table_rows)


def _render_curriculum_internship_xlsx(request: RenderRequest) -> bytes:
    ctx = request.context
    title = str(ctx.get("title", "Стажировка (сводка)"))
    org = request.organization_id or ctx.get("organization_id", "")
    header = [
        [_BRIEF_EXPORT_NOTE],
        ["Организация", str(org)],
        ["Приказ", str(ctx.get("order_id", ""))],
    ]
    table_rows = [
        ["№", "Название", "Работник", "Программа", "Смен", "Статус"],
        [
            "1",
            str(ctx.get("order_title", ctx.get("title", ""))),
            str(ctx.get("employee_name", "")),
            str(ctx.get("program_id", "")),
            str(ctx.get("required_shifts", "")),
            str(ctx.get("status", "")),
        ],
    ]
    return render_simple_xlsx(title, header + [[]] + table_rows)


def _render_medical_campaign_xlsx(request: RenderRequest) -> bytes:
    ctx = request.context
    title = str(ctx.get("title", "Медосмотр (сводка)"))
    org = request.organization_id or ctx.get("organization_id", "")
    header = [
        [_BRIEF_EXPORT_NOTE],
        ["Организация", str(org)],
        ["Кампания", str(ctx.get("campaign_id", ""))],
        ["Год", str(ctx.get("campaign_year", ""))],
        ["Вид", str(ctx.get("campaign_kind", ""))],
        ["Статус", str(ctx.get("workflow_status", ""))],
    ]
    table_rows: list[list[str]] = [["№", "ФИО", "Должность"]]
    employees = ctx.get("employees") or []
    if isinstance(employees, list):
        for idx, item in enumerate(employees, start=1):
            if not isinstance(item, dict):
                table_rows.append([str(idx), str(item), ""])
                continue
            table_rows.append(
                [
                    str(idx),
                    str(item.get("full_name", "")),
                    str(item.get("position_title", "")),
                ]
            )
    if len(table_rows) == 1:
        table_rows.append(["—", "Предпросмотр пуст", ""])
    return render_simple_xlsx(title, header + [[]] + table_rows)


def _render_sout_workplace_xlsx(request: RenderRequest) -> bytes:
    ctx = request.context
    title = str(ctx.get("title", "СОУТ (сводка)"))
    org = request.organization_id or ctx.get("organization_id", "")
    header = [
        [_BRIEF_EXPORT_NOTE],
        ["Организация", str(org)],
        ["Рабочее место", str(ctx.get("workplace_id", ""))],
    ]
    table_rows = [
        ["№", "Номер", "Название", "Группа факторов", "Класс"],
        [
            "1",
            str(ctx.get("workplace_number", "")),
            str(ctx.get("workplace_title", ctx.get("title", ""))),
            str(ctx.get("factor_group", "")),
            str(ctx.get("assessment_class", "")),
        ],
    ]
    return render_simple_xlsx(title, header + [[]] + table_rows)


def _render_ppe_issue_xlsx(request: RenderRequest) -> bytes:
    ctx = request.context
    title = str(ctx.get("title", "СИЗ (сводка)"))
    org = request.organization_id or ctx.get("organization_id", "")
    overdue = ctx.get("replacement_overdue")
    overdue_label = "" if overdue is None else ("да" if overdue else "нет")
    header = [
        [_BRIEF_EXPORT_NOTE],
        ["Организация", str(org)],
        ["Выдача", str(ctx.get("issue_id", ""))],
    ]
    table_rows = [
        ["№", "Название", "Работник", "Код ЕТН", "Замена до", "Просрочка"],
        [
            "1",
            str(ctx.get("issue_title", ctx.get("title", ""))),
            str(ctx.get("employee_name", "")),
            str(ctx.get("etn_profession_code", "")),
            str(ctx.get("replacement_due_date", "")),
            overdue_label,
        ],
    ]
    return render_simple_xlsx(title, header + [[]] + table_rows)


def _render_vaccination_event_xlsx(request: RenderRequest) -> bytes:
    ctx = request.context
    title = str(ctx.get("title", "Прививка (сводка)"))
    org = request.organization_id or ctx.get("organization_id", "")
    header = [
        [_BRIEF_EXPORT_NOTE],
        ["Организация", str(org)],
        ["Событие", str(ctx.get("event_id", ""))],
    ]
    table_rows = [
        ["№", "Работник", "Вакцина", "Дата", "Статус", "Следующий срок"],
        [
            "1",
            str(ctx.get("employee_name", "")),
            str(ctx.get("vaccine_code", "")),
            str(ctx.get("event_date", "")),
            str(ctx.get("record_status", "")),
            str(ctx.get("next_due_date", "")),
        ],
    ]
    return render_simple_xlsx(title, header + [[]] + table_rows)


def _render_risk_card_xlsx(request: RenderRequest) -> bytes:
    ctx = request.context
    title = str(ctx.get("title", "Карта риска (сводка)"))
    org = request.organization_id or ctx.get("organization_id", "")
    header = [
        [_BRIEF_EXPORT_NOTE],
        ["Организация", str(org)],
        ["Карта", str(ctx.get("card_id", ""))],
    ]
    table_rows = [
        ["№", "Должность", "Опасность", "Тяжесть", "Вероятность", "Балл"],
        [
            "1",
            str(ctx.get("position_title", "")),
            str(ctx.get("hazard_code", "")),
            str(ctx.get("severity", "")),
            str(ctx.get("probability", "")),
            str(ctx.get("risk_score", "")),
        ],
    ]
    return render_simple_xlsx(title, header + [[]] + table_rows)


def _render_incident_xlsx(request: RenderRequest) -> bytes:
    ctx = request.context
    title = str(ctx.get("title", "Происшествие (сводка)"))
    org = request.organization_id or ctx.get("organization_id", "")
    header = [
        ["Организация", str(org)],
        ["Случай", str(ctx.get("case_id", ""))],
        ["Тип", str(ctx.get("case_kind", ""))],
        ["Тяжесть", str(ctx.get("severity", ""))],
    ]
    table_rows: list[list[str]] = [["№", "Этап", "Срок", "Завершён"]]
    stages = ctx.get("stages") or []
    if isinstance(stages, list):
        for idx, item in enumerate(stages, start=1):
            if not isinstance(item, dict):
                table_rows.append([str(idx), str(item), "", ""])
                continue
            table_rows.append(
                [
                    str(idx),
                    str(item.get("title", item.get("stage_key", ""))),
                    str(item.get("due_at", "")),
                    str(item.get("completed_at", "")),
                ]
            )
    if len(table_rows) == 1:
        table_rows.append(["—", "Этапы не заданы", "", ""])
    return render_simple_xlsx(title, header + [[]] + table_rows)


def _render_ot_plan_annual_xlsx(request: RenderRequest) -> bytes:
    ctx = request.context
    title = str(ctx.get("title", "Годовой план мероприятий"))
    org = request.organization_id or ctx.get("organization_id", "")
    header = [
        ["Организация", str(org)],
        ["Год", str(ctx.get("plan_year", ""))],
    ]
    table_rows: list[list[str]] = [["№", "Мероприятие", "Источник", "Статус", "Срок"]]
    items = ctx.get("items") or []
    if isinstance(items, list):
        for idx, item in enumerate(items, start=1):
            if not isinstance(item, dict):
                table_rows.append([str(idx), str(item), "", "", ""])
                continue
            table_rows.append(
                [
                    str(idx),
                    str(item.get("title", "")),
                    str(item.get("source_type", "")),
                    str(item.get("item_status", "")),
                    str(item.get("due_date", "")),
                ]
            )
    if len(table_rows) == 1:
        table_rows.append(["—", "Пункты плана отсутствуют", "", "", ""])
    return render_simple_xlsx(title, header + [[]] + table_rows)


def _render_sfr_case_xlsx(request: RenderRequest) -> bytes:
    ctx = request.context
    title = str(ctx.get("title", "Кейс СФР (сводка)"))
    org = request.organization_id or ctx.get("organization_id", "")
    calc = ctx.get("calculation") if isinstance(ctx.get("calculation"), dict) else {}
    header = [
        ["Организация", str(org)],
        ["Год", str(ctx.get("fiscal_year", ""))],
        ["Лимит (коп.)", str(calc.get("limit_kopecks", ctx.get("calculated_limit_kopecks", "")))],
        ["Использовано (коп.)", str(calc.get("used_kopecks", ctx.get("used_amount_kopecks", "")))],
    ]
    table_rows: list[list[str]] = [["№", "Модуль", "Сумма (коп.)", "Примечание"]]
    transfers = ctx.get("transfers") or []
    if isinstance(transfers, list):
        for idx, item in enumerate(transfers, start=1):
            if not isinstance(item, dict):
                table_rows.append([str(idx), "", str(item), ""])
                continue
            table_rows.append(
                [
                    str(idx),
                    str(item.get("source_module", "")),
                    str(item.get("amount_kopecks", "")),
                    str(item.get("note", "")),
                ]
            )
    if len(table_rows) == 1:
        table_rows.append(["—", "", "Переносов нет", ""])
    return render_simple_xlsx(title, header + [[]] + table_rows)


def _render_instruction_xlsx(request: RenderRequest) -> bytes:
    ctx = request.context
    title = str(ctx.get("title", "Инструкция по ОТ (сводка)"))
    org = request.organization_id or ctx.get("organization_id", "")
    header = [
        ["Организация", str(org)],
        ["Проект", str(ctx.get("project_id", ""))],
        ["Статус выпуска", str(ctx.get("workflow_status", ""))],
        ["Дата пересмотра", str(ctx.get("review_due_date", ""))],
    ]
    lines = ctx.get("paragraphs") or []
    table: list[list[str]] = [["Раздел", "Текст"]]
    if isinstance(lines, list) and lines:
        for idx, line in enumerate(lines, start=1):
            table.append([str(idx), str(line)])
    else:
        table.append(["1", "(краткая выгрузка — не полный текст инструкции)"])
    return render_simple_xlsx(title, header + [[]] + table)


def _render_m18_m21_brief_xlsx(request: RenderRequest) -> bytes:
    ctx = request.context
    title = str(ctx.get("title", "Сводка модуля"))
    org = request.organization_id or ctx.get("organization_id", "")
    rows: list[list[str]] = [
        ["Организация", str(org)],
        ["Ресурс", str(ctx.get("resource_id", ""))],
    ]
    for label, key in (
        ("Название", "resource_title"),
        ("Статус", "status"),
        ("Дополнительно", "detail"),
    ):
        if ctx.get(key) not in (None, ""):
            rows.append([label, str(ctx[key])])
    return render_simple_xlsx(title, rows)


def _render_training_journal_xlsx(request: RenderRequest) -> bytes:
    ctx = request.context
    title = str(ctx.get("title", "Журнал регистрации инструктажей"))
    org = request.organization_id or ctx.get("organization_id", "")
    lines = ctx.get("lines") or ctx.get("paragraphs") or []
    table: list[list[str]] = [["ФИО", "Должность", "Примечание"]]
    employees = ctx.get("employees") or []
    if isinstance(employees, list) and employees:
        for item in employees:
            if isinstance(item, dict):
                table.append(
                    [
                        str(item.get("full_name", "")),
                        str(item.get("position_title", "")),
                        str(item.get("note", "")),
                    ]
                )
    elif isinstance(lines, list) and lines:
        for line in lines:
            table.append([str(line), "", ""])
    else:
        table.append(["(заглушка: заполните журнал в целевом макете)", "", ""])
    rows: list[list[str]] = [[f"Организация: {org}"]] + table
    return render_simple_xlsx(title, rows)
