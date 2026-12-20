from __future__ import annotations

import io

from docx import Document

from infrastructure.document_generation.registry import RenderRequest, default_registry
from infrastructure.document_generation.xlsx_renderer import (
    _render_builtin_xlsx,
    _render_curriculum_internship_xlsx,
    _render_curriculum_program_xlsx,
    _render_incident_xlsx,
    _render_instruction_xlsx,
    _render_m18_m21_brief_xlsx,
    _render_medical_campaign_xlsx,
    _render_ot_plan_annual_xlsx,
    _render_ppe_issue_xlsx,
    _render_prescription_xlsx,
    _render_risk_card_xlsx,
    _render_vaccination_event_xlsx,
    _render_sfr_case_xlsx,
    _render_sout_workplace_xlsx,
    _render_timesheet_t13_xlsx,
    _render_training_journal_xlsx,
    _render_work_permit_xlsx,
)
from infrastructure.document_generation.zip_builder import _render_document_pack_zip


def render_simple_docx(title: str, paragraphs: list[str]) -> bytes:
    doc = Document()
    doc.add_heading(title, level=1)
    for p in paragraphs:
        doc.add_paragraph(p)
    buf = io.BytesIO()
    doc.save(buf)
    return buf.getvalue()


def build_audit_report_sections(request: RenderRequest) -> list[tuple[str, int]]:
    """Структура отчёта М01 (приложение Б): секции из контекста, без файла-шаблона."""
    ctx = request.context
    org = request.organization_id or ctx.get("organization_id", "")
    title = str(ctx.get("title", "Аудит"))
    payload = ctx.get("payload") or {}
    sections: list[tuple[str, int]] = []

    sections.append(("Титульный лист", 1))
    sections.append((title, 2))
    sections.append((f"Организация: {org}", 0))
    inspection_date = (
        ctx.get("inspection_date") or payload.get("inspection_date") or payload.get("date")
    )
    if inspection_date:
        sections.append((f"Дата проверки: {inspection_date}", 0))
    status = ctx.get("status")
    if status:
        sections.append((f"Статус проверки: {status}", 0))

    sections.append(("Оглавление", 1))
    sections.append(("(автособираемый список разделов — в целевом макете Word)", 0))

    sections.append(("Общие сведения о проверке", 1))
    for key in ("auditor_name", "site_name", "industry_block"):
        val = ctx.get(key) or payload.get(key)
        if val:
            sections.append((f"{key}: {val}", 0))

    penalties = ctx.get("penalties") or payload.get("penalties") or {}
    penalty_line = _format_penalties(penalties if isinstance(penalties, dict) else {})
    if penalty_line:
        sections.append(("Суммарные штрафы", 1))
        sections.append((penalty_line, 0))

    items = ctx.get("items") or payload.get("items") or []
    if isinstance(items, list) and items:
        sections.append(("Результаты проверки (пункты чек-листа)", 1))
        for idx, item in enumerate(items, start=1):
            if not isinstance(item, dict):
                sections.append((f"{idx}. {item}", 0))
                continue
            text = item.get("text") or item.get("answer") or item.get("title") or ""
            answer = item.get("answer", "")
            line = f"{idx}. {text}"
            if answer:
                line += f" — {answer}"
            basis = item.get("legal_basis")
            if basis:
                line += f". Основание: {basis}"
            item_pen = item.get("penalties")
            if isinstance(item_pen, dict):
                formatted = _format_penalties(item_pen)
                if formatted:
                    line += f" ({formatted})"
            sections.append((line, 0))

    plan = ctx.get("remediation_plan")
    if isinstance(plan, dict) and plan:
        sections.append(("План устранения нарушений", 1))
        items_plan = plan.get("items") or plan.get("steps") or []
        if isinstance(items_plan, list):
            for idx, step in enumerate(items_plan, start=1):
                if isinstance(step, dict):
                    sections.append(
                        (
                            f"{idx}. {step.get('title') or step.get('text') or step.get('description', '')}",
                            0,
                        )
                    )
                else:
                    sections.append((f"{idx}. {step}", 0))
        else:
            sections.append((str(items_plan), 0))
    elif plan and not isinstance(plan, dict):
        sections.append(("План устранения", 1))
        sections.append((str(plan), 0))

    sections.append(("Диаграммы и аналитика", 1))
    sections.append(("(заглушка: графики просрочек и динамики — в целевом макете)", 0))

    extra = ctx.get("sections")
    if isinstance(extra, list):
        for block in extra:
            if isinstance(block, dict):
                heading = block.get("heading")
                if heading:
                    sections.append((str(heading), 1))
                for line in block.get("lines") or []:
                    sections.append((str(line), 0))
            elif block:
                sections.append((str(block), 0))

    return sections


def _write_sections_to_document(doc: Document, sections: list[tuple[str, int]]) -> None:
    from infrastructure.document_generation.docx_template_file import append_sections

    append_sections(doc, sections)


def _format_penalties(penalties: dict) -> str:
    parts: list[str] = []
    for key, label in (("dl", "ДЛ"), ("ip", "ИП"), ("ul", "ЮЛ")):
        if key in penalties and penalties[key] not in (None, ""):
            parts.append(f"{label}: {penalties[key]}")
    return "; ".join(parts) if parts else ""


def _render_audit_report_docx(request: RenderRequest) -> bytes:
    ctx = request.context
    title = str(ctx.get("title", "Аудит"))
    paragraphs = [str(p) for p in ctx.get("paragraphs", [])]
    if paragraphs:
        return render_simple_docx(title, paragraphs)
    doc = Document()
    _write_sections_to_document(doc, build_audit_report_sections(request))
    buf = io.BytesIO()
    doc.save(buf)
    return buf.getvalue()


def _violation_lines(violations: object) -> list[str]:
    if not isinstance(violations, list) or not violations:
        return []
    lines = ["Нарушения:"]
    for idx, item in enumerate(violations, start=1):
        if not isinstance(item, dict):
            lines.append(f"{idx}. {item}")
            continue
        line = f"{idx}. {item.get('department_name', '')}: {item.get('measure', '')}"
        if item.get("due_date"):
            line += f" (срок: {item['due_date']})"
        if item.get("overdue"):
            line += " [ПРОСРОЧЕНО]"
        lines.append(line)
    return lines


def build_prescription_file_sections(request: RenderRequest) -> list[tuple[str, int]]:
    """Поля обхода, которых нет в файле M02: ступень, статус, нарушения."""
    ctx = request.context
    lines: list[str] = []
    if ctx.get("stage"):
        lines.append(f"Ступень обхода: {ctx['stage']}")
    if ctx.get("status"):
        lines.append(f"Статус: {ctx['status']}")
    lines.extend(_violation_lines(ctx.get("violations")))
    return [(line, 0) for line in lines]


def build_readme_file_sections(request: RenderRequest) -> list[tuple[str, int]]:
    """Реквизиты из уже собранного контекста пакета; пустые ключи не печатаем."""
    ctx = request.context
    sections: list[tuple[str, int]] = []
    org_id = str(request.organization_id or ctx.get("organization_id") or "").strip()
    org_name = str(ctx.get("org_name") or "").strip()
    if org_name and org_name != org_id:
        sections.append((f"Организация: {org_name}", 0))
    for key, label in (("inn", "ИНН"), ("address", "Адрес"), ("head_fio", "Руководитель")):
        value = str(ctx.get(key) or "").strip()
        if value:
            sections.append((f"{label}: {value}", 0))
    sections.append(("Состав пакета — см. оглавление архива ZIP.", 0))
    return sections


def _render_prescription_word(request: RenderRequest) -> bytes:
    ctx = request.context
    title = str(ctx.get("title", "Предписание"))
    org = request.organization_id or ctx.get("organization_id", "")
    round_id = ctx.get("round_id", "")
    paragraphs = [str(p) for p in ctx.get("paragraphs", [])]
    if not paragraphs:
        paragraphs = [f"Организация: {org}", f"Обход: {round_id}"]
    paragraphs.extend(_violation_lines(ctx.get("violations")))
    return render_simple_docx(title, paragraphs)


def _render_work_permit_word(request: RenderRequest) -> bytes:
    ctx = request.context
    title = str(ctx.get("title", "Наряд-допуск"))
    org = request.organization_id or ctx.get("organization_id", "")
    paragraphs = [str(p) for p in ctx.get("paragraphs", [])]
    if not paragraphs:
        paragraphs = [
            f"Организация: {org}",
            f"Наряд: {ctx.get('permit_id', '')}",
            f"Вид работ: {ctx.get('template_kind', '')}",
            f"Статус: {ctx.get('workflow_status', '')}",
            f"Действует с: {ctx.get('valid_from', '')}",
            f"Действует до: {ctx.get('valid_until', '')}",
        ]
    participants = ctx.get("participants") or []
    if isinstance(participants, list) and participants:
        paragraphs.append("Участники:")
        for idx, item in enumerate(participants, start=1):
            if not isinstance(item, dict):
                paragraphs.append(f"{idx}. {item}")
                continue
            line = f"{idx}. {item.get('full_name', '')} ({item.get('role', '')})"
            flags = []
            if item.get("training_ok") is not None:
                flags.append(f"обучение: {'OK' if item['training_ok'] else 'нет'}")
            if item.get("medical_ok") is not None:
                flags.append(f"медосмотр: {'OK' if item['medical_ok'] else 'нет'}")
            if item.get("ppe_ok") is not None:
                flags.append(f"СИЗ: {'OK' if item['ppe_ok'] else 'нет'}")
            if flags:
                line += " — " + ", ".join(flags)
            paragraphs.append(line)
    return render_simple_docx(title, paragraphs)


_BRIEF_EXPORT_NOTE = "Краткая выгрузка. Это не полный макет приложения Б."


def _render_curriculum_program_word(request: RenderRequest) -> bytes:
    ctx = request.context
    title = str(ctx.get("title", "Программа обучения"))
    org = request.organization_id or ctx.get("organization_id", "")
    paragraphs = [str(p) for p in ctx.get("paragraphs", [])]
    if not paragraphs:
        blockers = ctx.get("approval_blockers") or []
        blocker_line = "; ".join(str(x) for x in blockers) if blockers else "нет"
        paragraphs = [
            _BRIEF_EXPORT_NOTE,
            f"Организация: {org}",
            f"Программа: {ctx.get('program_id', '')}",
            f"Вид: {ctx.get('program_type', '')}",
            f"Статус: {ctx.get('workflow_status', '')}",
            f"Часы: {ctx.get('total_hours', '')}",
            f"Доля практики, %: {ctx.get('practice_percent', '')}",
            f"Замечания к утверждению: {blocker_line}",
            "Это не полный учебный план и не макет приложения Б.",
        ]
    return render_simple_docx(title, paragraphs)


def _render_curriculum_internship_word(request: RenderRequest) -> bytes:
    ctx = request.context
    title = str(ctx.get("title", "Приказ о стажировке"))
    org = request.organization_id or ctx.get("organization_id", "")
    paragraphs = [str(p) for p in ctx.get("paragraphs", [])]
    if not paragraphs:
        paragraphs = [
            _BRIEF_EXPORT_NOTE,
            f"Организация: {org}",
            f"Приказ: {ctx.get('order_id', '')}",
            f"Работник: {ctx.get('employee_name', '')}",
            f"Программа: {ctx.get('program_id', '')}",
            f"Требуется смен: {ctx.get('required_shifts', '')}",
            f"Статус: {ctx.get('status', '')}",
            "Это не приказ о стажировке, лист и приказ о допуске из приложения Б.",
        ]
    return render_simple_docx(title, paragraphs)


def _render_medical_campaign_word(request: RenderRequest) -> bytes:
    ctx = request.context
    title = str(ctx.get("title", "Кампания медосмотра"))
    org = request.organization_id or ctx.get("organization_id", "")
    paragraphs = [str(p) for p in ctx.get("paragraphs", [])]
    if not paragraphs:
        paragraphs = [
            _BRIEF_EXPORT_NOTE,
            f"Организация: {org}",
            f"Кампания: {ctx.get('campaign_id', '')}",
            f"Год: {ctx.get('campaign_year', '')}",
            f"Вид: {ctx.get('campaign_kind', '')}",
            f"Статус: {ctx.get('workflow_status', '')}",
            "Подбор работников — краткий предпросмотр по организации, не список по приказу 29н.",
        ]
    employees = ctx.get("employees") or []
    if isinstance(employees, list) and employees:
        paragraphs.append("Работники (предпросмотр):")
        for idx, item in enumerate(employees, start=1):
            if not isinstance(item, dict):
                paragraphs.append(f"{idx}. {item}")
                continue
            paragraphs.append(
                f"{idx}. {item.get('full_name', '')} — {item.get('position_title', '')}"
            )
    return render_simple_docx(title, paragraphs)


def _render_sout_workplace_word(request: RenderRequest) -> bytes:
    ctx = request.context
    title = str(ctx.get("title", "Рабочее место СОУТ"))
    org = request.organization_id or ctx.get("organization_id", "")
    paragraphs = [str(p) for p in ctx.get("paragraphs", [])]
    if not paragraphs:
        paragraphs = [
            _BRIEF_EXPORT_NOTE,
            f"Организация: {org}",
            f"Рабочее место: {ctx.get('workplace_id', '')}",
            f"Номер: {ctx.get('workplace_number', '')}",
            f"Группа факторов: {ctx.get('factor_group', '')}",
            f"Класс условий: {ctx.get('assessment_class', '')}",
            f"Статус: {ctx.get('status', '')}",
            "XML для ФГИС СОУТ выгружается отдельно и в этот файл не входит.",
        ]
    return render_simple_docx(title, paragraphs)


def _render_ppe_issue_word(request: RenderRequest) -> bytes:
    ctx = request.context
    title = str(ctx.get("title", "Выдача СИЗ"))
    org = request.organization_id or ctx.get("organization_id", "")
    paragraphs = [str(p) for p in ctx.get("paragraphs", [])]
    if not paragraphs:
        overdue = ctx.get("replacement_overdue")
        overdue_label = "" if overdue is None else ("да" if overdue else "нет")
        paragraphs = [
            _BRIEF_EXPORT_NOTE,
            f"Организация: {org}",
            f"Выдача: {ctx.get('issue_id', '')}",
            f"Работник: {ctx.get('employee_name', '')}",
            f"Код ЕТН: {ctx.get('etn_profession_code', '')}",
            f"Норма: {ctx.get('ppe_norm_code', '')}",
            f"Дата выдачи: {ctx.get('issue_date', '')}",
            f"Срок носки, дней: {ctx.get('wear_days', '')}",
            f"Размер: {ctx.get('size_label', '')}",
            f"Замена до: {ctx.get('replacement_due_date', '')}",
            f"Просрочена замена: {overdue_label}",
            "Это не личная карточка учёта выдачи СИЗ.",
        ]
    return render_simple_docx(title, paragraphs)


def _render_vaccination_event_word(request: RenderRequest) -> bytes:
    ctx = request.context
    title = str(ctx.get("title", "Прививка"))
    org = request.organization_id or ctx.get("organization_id", "")
    paragraphs = [str(p) for p in ctx.get("paragraphs", [])]
    if not paragraphs:
        paragraphs = [
            _BRIEF_EXPORT_NOTE,
            f"Организация: {org}",
            f"Событие: {ctx.get('event_id', '')}",
            f"Работник: {ctx.get('employee_name', '')}",
            f"Вакцина: {ctx.get('vaccine_code', '')}",
            f"Дата: {ctx.get('event_date', '')}",
            f"Статус: {ctx.get('record_status', '')}",
            f"Следующий срок: {ctx.get('next_due_date', '')}",
            f"Доза: {ctx.get('dose_number', '')}",
            "Это не журнал прививок и не список в медицинский центр.",
        ]
    return render_simple_docx(title, paragraphs)


def _render_risk_card_word(request: RenderRequest) -> bytes:
    ctx = request.context
    title = str(ctx.get("title", "Карта профессионального риска"))
    org = request.organization_id or ctx.get("organization_id", "")
    paragraphs = [str(p) for p in ctx.get("paragraphs", [])]
    if not paragraphs:
        paragraphs = [
            _BRIEF_EXPORT_NOTE,
            f"Организация: {org}",
            f"Карта: {ctx.get('card_id', '')}",
            f"Должность: {ctx.get('position_title', '')}",
            f"Опасность: {ctx.get('hazard_code', '')}",
            f"Тяжесть: {ctx.get('severity', '')}",
            f"Вероятность: {ctx.get('probability', '')}",
            f"Балл: {ctx.get('risk_score', '')}",
            "Это не полный отчёт комиссии по оценке рисков.",
        ]
    measures = ctx.get("control_measures") or []
    if isinstance(measures, list) and measures:
        paragraphs.append("Меры управления:")
        for idx, item in enumerate(measures, start=1):
            if isinstance(item, dict):
                paragraphs.append(f"{idx}. {item.get('title', item.get('ppe_norm_code', item))}")
            else:
                paragraphs.append(f"{idx}. {item}")
    return render_simple_docx(title, paragraphs)


def _render_incident_word(request: RenderRequest) -> bytes:
    ctx = request.context
    title = str(ctx.get("title", "Карточка происшествия"))
    org = request.organization_id or ctx.get("organization_id", "")
    paragraphs = [str(p) for p in ctx.get("paragraphs", [])]
    if not paragraphs:
        paragraphs = [
            f"Организация: {org}",
            f"Тип: {ctx.get('case_kind', '')}",
            f"Тяжесть: {ctx.get('severity', '')}",
            f"Дата: {ctx.get('incident_date', '')}",
            f"Статус workflow: {ctx.get('workflow_status', '')}",
        ]
    stages = ctx.get("stages") or []
    if isinstance(stages, list) and stages:
        paragraphs.append("Этапы расследования:")
        for idx, item in enumerate(stages, start=1):
            if not isinstance(item, dict):
                paragraphs.append(f"{idx}. {item}")
                continue
            line = f"{idx}. {item.get('title', item.get('stage_key', ''))}"
            if item.get("completed_at"):
                line += f" — завершён {item['completed_at']}"
            paragraphs.append(line)
    return render_simple_docx(title, paragraphs)


def _render_ot_plan_annual_word(request: RenderRequest) -> bytes:
    ctx = request.context
    title = str(ctx.get("title", "Годовой план мероприятий по ОТ"))
    org = request.organization_id or ctx.get("organization_id", "")
    paragraphs = [str(p) for p in ctx.get("paragraphs", [])] or [
        f"Организация: {org}",
        f"Год плана: {ctx.get('plan_year', '')}",
    ]
    items = ctx.get("items") or []
    if isinstance(items, list) and items:
        paragraphs.append("Мероприятия:")
        for idx, item in enumerate(items, start=1):
            if not isinstance(item, dict):
                paragraphs.append(f"{idx}. {item}")
                continue
            line = f"{idx}. {item.get('title', '')} [{item.get('item_status', '')}]"
            if item.get("due_date"):
                line += f", срок {item['due_date']}"
            paragraphs.append(line)
    return render_simple_docx(title, paragraphs)


def _render_sfr_case_word(request: RenderRequest) -> bytes:
    ctx = request.context
    title = str(ctx.get("title", "Отчёт по возмещению из СФР"))
    org = request.organization_id or ctx.get("organization_id", "")
    calc = ctx.get("calculation") if isinstance(ctx.get("calculation"), dict) else {}
    paragraphs = [str(p) for p in ctx.get("paragraphs", [])] or [
        f"Организация: {org}",
        f"Отчётный год: {ctx.get('fiscal_year', '')}",
        f"Режим расчёта: {ctx.get('calculation_mode', '')}",
        f"Лимит: {calc.get('limit_kopecks', ctx.get('calculated_limit_kopecks', ''))} коп.",
        f"Использовано: {calc.get('used_kopecks', ctx.get('used_amount_kopecks', ''))} коп.",
    ]
    if calc.get("remaining_kopecks") is not None:
        paragraphs.append(f"Остаток: {calc['remaining_kopecks']} коп.")
    transfers = ctx.get("transfers") or []
    if isinstance(transfers, list) and transfers:
        paragraphs.append("Переносы затрат:")
        for idx, item in enumerate(transfers, start=1):
            if not isinstance(item, dict):
                paragraphs.append(f"{idx}. {item}")
                continue
            paragraphs.append(
                f"{idx}. {item.get('source_module', '')}: {item.get('amount_kopecks', '')} коп."
            )
    return render_simple_docx(title, paragraphs)


def _render_instruction_word(request: RenderRequest) -> bytes:
    ctx = request.context
    title = str(ctx.get("title", "Инструкция по охране труда"))
    paragraphs = [str(p) for p in ctx.get("paragraphs", [])] or [
        f"Организация: {request.organization_id or ctx.get('organization_id', '')}",
        f"Статус: {ctx.get('workflow_status', 'draft')}",
    ]
    return render_simple_docx(title, paragraphs)


def _render_m18_m21_brief_word(request: RenderRequest) -> bytes:
    ctx = request.context
    title = str(ctx.get("title", "Сводка модуля"))
    org = request.organization_id or ctx.get("organization_id", "")
    paragraphs = [str(p) for p in ctx.get("paragraphs", [])]
    if not paragraphs:
        paragraphs = [
            _BRIEF_EXPORT_NOTE,
            f"Организация: {org}",
            f"Ресурс: {ctx.get('resource_id', '')}",
            f"Название: {ctx.get('resource_title', '')}",
            f"Статус: {ctx.get('status', '')}",
            str(ctx.get("detail", "")),
        ]
    return render_simple_docx(title, paragraphs)


def builtin_renderer(code: str):
    """Встроенный рендерер по коду (для fallback при файловом шаблоне)."""
    return _BUILTIN_RENDERERS.get(code)


_BUILTIN_RENDERERS: dict[str, object] = {}


def _remember_builtin(code: str, fn) -> None:
    _BUILTIN_RENDERERS[code] = fn


def bootstrap_builtin_templates() -> None:
    """Встроенные коды; метаданные из БД — `bootstrap_db_templates` при старте API."""
    default_registry.register(
        "builtin.simple_docx",
        lambda r: render_simple_docx(
            str(r.context.get("title", "Документ")),
            [str(p) for p in r.context.get("paragraphs", [])] or [" "],
        ),
    )
    default_registry.register("audit.report_word", _render_audit_report_docx)
    _remember_builtin("audit.report_word", _render_audit_report_docx)
    default_registry.register("prescriptions.prescription_word", _render_prescription_word)
    _remember_builtin("prescriptions.prescription_word", _render_prescription_word)
    default_registry.register("instructions.instruction_word", _render_instruction_word)
    _remember_builtin("instructions.instruction_word", _render_instruction_word)
    default_registry.register("instructions.instruction_xlsx", _render_instruction_xlsx)
    _remember_builtin("instructions.instruction_xlsx", _render_instruction_xlsx)
    for code in (
        "exams.session_word",
        "chatbot_courses.course_word",
        "plant3d.site_word",
        "equipment.unit_word",
    ):
        default_registry.register(code, _render_m18_m21_brief_word)
        _remember_builtin(code, _render_m18_m21_brief_word)
    for code in (
        "exams.session_xlsx",
        "chatbot_courses.course_xlsx",
        "plant3d.site_xlsx",
        "equipment.unit_xlsx",
    ):
        default_registry.register(code, _render_m18_m21_brief_xlsx)
        _remember_builtin(code, _render_m18_m21_brief_xlsx)
    default_registry.register("document_pack.readme_word", _render_document_pack_readme_word)
    _remember_builtin("document_pack.readme_word", _render_document_pack_readme_word)
    default_registry.register("document_pack.section_word", _render_document_pack_section_word)
    _remember_builtin("document_pack.section_word", _render_document_pack_section_word)
    default_registry.register("builtin.simple_xlsx", _render_builtin_xlsx)
    default_registry.register("timesheet.t13_xlsx", _render_timesheet_t13_xlsx)
    _remember_builtin("timesheet.t13_xlsx", _render_timesheet_t13_xlsx)
    default_registry.register("prescriptions.prescription_xlsx", _render_prescription_xlsx)
    _remember_builtin("prescriptions.prescription_xlsx", _render_prescription_xlsx)
    default_registry.register("training.training_journal_xlsx", _render_training_journal_xlsx)
    _remember_builtin("training.training_journal_xlsx", _render_training_journal_xlsx)
    default_registry.register("incidents.incident_word", _render_incident_word)
    _remember_builtin("incidents.incident_word", _render_incident_word)
    default_registry.register("incidents.incident_xlsx", _render_incident_xlsx)
    _remember_builtin("incidents.incident_xlsx", _render_incident_xlsx)
    default_registry.register("work_permits.permit_word", _render_work_permit_word)
    _remember_builtin("work_permits.permit_word", _render_work_permit_word)
    default_registry.register("work_permits.permit_xlsx", _render_work_permit_xlsx)
    _remember_builtin("work_permits.permit_xlsx", _render_work_permit_xlsx)
    default_registry.register("curricula.program_word", _render_curriculum_program_word)
    _remember_builtin("curricula.program_word", _render_curriculum_program_word)
    default_registry.register("curricula.program_xlsx", _render_curriculum_program_xlsx)
    _remember_builtin("curricula.program_xlsx", _render_curriculum_program_xlsx)
    default_registry.register("curricula.internship_word", _render_curriculum_internship_word)
    _remember_builtin("curricula.internship_word", _render_curriculum_internship_word)
    default_registry.register("curricula.internship_xlsx", _render_curriculum_internship_xlsx)
    _remember_builtin("curricula.internship_xlsx", _render_curriculum_internship_xlsx)
    default_registry.register("medical.campaign_word", _render_medical_campaign_word)
    _remember_builtin("medical.campaign_word", _render_medical_campaign_word)
    default_registry.register("medical.campaign_xlsx", _render_medical_campaign_xlsx)
    _remember_builtin("medical.campaign_xlsx", _render_medical_campaign_xlsx)
    default_registry.register("sout.workplace_word", _render_sout_workplace_word)
    _remember_builtin("sout.workplace_word", _render_sout_workplace_word)
    default_registry.register("sout.workplace_xlsx", _render_sout_workplace_xlsx)
    _remember_builtin("sout.workplace_xlsx", _render_sout_workplace_xlsx)
    default_registry.register("ppe.issue_word", _render_ppe_issue_word)
    _remember_builtin("ppe.issue_word", _render_ppe_issue_word)
    default_registry.register("ppe.issue_xlsx", _render_ppe_issue_xlsx)
    _remember_builtin("ppe.issue_xlsx", _render_ppe_issue_xlsx)
    default_registry.register("vaccination.event_word", _render_vaccination_event_word)
    _remember_builtin("vaccination.event_word", _render_vaccination_event_word)
    default_registry.register("vaccination.event_xlsx", _render_vaccination_event_xlsx)
    _remember_builtin("vaccination.event_xlsx", _render_vaccination_event_xlsx)
    default_registry.register("risk_assessment.card_word", _render_risk_card_word)
    _remember_builtin("risk_assessment.card_word", _render_risk_card_word)
    default_registry.register("risk_assessment.card_xlsx", _render_risk_card_xlsx)
    _remember_builtin("risk_assessment.card_xlsx", _render_risk_card_xlsx)
    default_registry.register("ot_plan.annual_word", _render_ot_plan_annual_word)
    _remember_builtin("ot_plan.annual_word", _render_ot_plan_annual_word)
    default_registry.register("ot_plan.annual_xlsx", _render_ot_plan_annual_xlsx)
    _remember_builtin("ot_plan.annual_xlsx", _render_ot_plan_annual_xlsx)
    default_registry.register("sfr.case_word", _render_sfr_case_word)
    _remember_builtin("sfr.case_word", _render_sfr_case_word)
    default_registry.register("sfr.case_xlsx", _render_sfr_case_xlsx)
    _remember_builtin("sfr.case_xlsx", _render_sfr_case_xlsx)
    default_registry.register("cockpit.summary_word", _render_cockpit_summary_word)
    _remember_builtin("cockpit.summary_word", _render_cockpit_summary_word)
    default_registry.register("document_pack.archive_zip", _render_document_pack_zip)
    from infrastructure.document_generation.bootstrap_db_templates import (
        register_repo_docx_templates,
    )

    register_repo_docx_templates()


def _render_cockpit_summary_word(request: RenderRequest) -> bytes:
    ctx = request.context
    title = str(ctx.get("title", "Сводка пульта специалиста"))
    paragraphs = [str(p) for p in ctx.get("paragraphs", [])] or [_BRIEF_EXPORT_NOTE]
    return render_simple_docx(title, paragraphs)


def _render_document_pack_readme_word(request: RenderRequest) -> bytes:
    ctx = request.context
    org = (
        str(ctx.get("org_name") or "").strip()
        or request.organization_id
        or ctx.get("organization_id", "")
    )
    title = str(ctx.get("title", "Пакет документов организации"))
    paragraphs = [f"Организация: {org}", "Состав пакета — см. оглавление архива ZIP."]
    return render_simple_docx(title, paragraphs)


def _render_document_pack_section_word(request: RenderRequest) -> bytes:
    ctx = request.context
    org = (
        str(ctx.get("org_name") or "").strip()
        or request.organization_id
        or ctx.get("organization_id", "")
    )
    title = str(ctx.get("section_title") or ctx.get("title", "Раздел пакета"))
    code = str(ctx.get("deliverable_code", ""))
    paragraphs = [
        f"Организация: {org}",
        f"Код deliverable: {code}",
        "Заглушка этапа 2 (полный Word по шаблонам приложения Б — plan-m04-polnyj-sostav.md).",
    ]
    gaps = ctx.get("gaps") or []
    if isinstance(gaps, list) and gaps:
        paragraphs.append("Незаполненные поля анкеты (пробелы):")
        paragraphs.extend(f"- {gap}" for gap in gaps)
    sheet_key = {
        "section_dangerous_works": "dangerous_works",
        "section_suot": "general",
    }.get(code)
    questionnaire = ctx.get("questionnaire") or {}
    if sheet_key and isinstance(questionnaire, dict) and sheet_key in questionnaire:
        paragraphs.append(f"Данные анкеты (лист {sheet_key}): подстановка на следующем этапе.")
    return render_simple_docx(title, paragraphs)
