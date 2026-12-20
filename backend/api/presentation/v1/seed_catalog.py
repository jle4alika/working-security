"""Сидер витрины и модулей по ТЗ §6.1."""

from __future__ import annotations

import asyncio

from sqlalchemy import select

from domains.ot.infrastructure.models import (
    DocumentTemplateModel,
    FaqEntryModel,
    LegalDocumentVersionModel,
    ModuleDefinitionModel,
    ModuleDeliverableModel,
    ReferenceEditionModel,
    TariffModuleAccessModel,
    TariffPlanModel,
)
from infrastructure.postgres.session import session_maker

TARIFFS = [
    ("t5", "УРСОТ 5", 5, 5000, 50000, False, False, 1),
    ("t10", "УРСОТ 10", 10, 7000, 70000, False, False, 2),
    ("t20", "УРСОТ 20", 20, 10000, 100000, True, False, 3),
    ("t50", "УРСОТ 50", 50, 20000, 200000, True, False, 4),
    ("tmax", "Максимум", None, 40000, 400000, True, True, 5),
]

MODULES = [
    ("M01", "docs_control", "Аудит", "audit", False),
    ("M02", "docs_control", "Предписания", "prescriptions", False),
    ("M03", "docs_control", "Инструкции", "instructions", False),
    ("M04", "docs_control", "Пакет документов", "document-pack", False),
    ("M05", "workforce", "Обучение и работники", "training", False),
    ("M06", "workforce", "Программы и стажировки", "curricula", False),
    ("M07", "workforce", "Табель Т-13", "timesheet", False),
    ("M08", "workforce", "Медосмотры", "medical", False),
    ("M09", "workforce", "Прививки", "vaccination", False),
    ("M10", "conditions", "Профриски", "risks", False),
    ("M11", "conditions", "СОУТ", "sout", False),
    ("M12", "conditions", "СИЗ", "ppe", False),
    ("M13", "conditions", "Происшествия", "incidents", False),
    ("M14", "conditions", "Наряды-допуски", "work-permits", False),
    ("M15", "planning", "Пульт", "cockpit", False),
    ("M16", "planning", "План мероприятий", "ot-plan", False),
    ("M17", "planning", "СФР", "sfr", False),
    ("M18", "extended", "3D-карта", "plant3d", True),
    ("M19", "extended", "Экзаменатор", "exams", True),
    ("M20", "extended", "Учебный чат-бот", "chatbot", True),
    ("M21", "extended", "Оборудование", "equipment", True),
]

REFERENCE_EDITIONS = [
    ("app_a", "demo-2026", "seed://reference-editions/app_a/demo-2026"),
    ("app_b", "2025.1", "seed://reference-editions/app_b/2025.1"),
]

# storage_key — путь относительно корня backend/
DOCUMENT_TEMPLATES = [
    (
        "M01",
        "audit.report_word",
        "app_b",
        "templates/app_b/M01_audit_report.docx",
        "Отчёт аудита Word",
    ),
    (
        "M02",
        "prescriptions.prescription_word",
        "app_b",
        "templates/app_b/M02_prescription.docx",
        "Акт предписания Word",
    ),
    (
        "M04",
        "document_pack.readme_word",
        "app_b",
        "templates/app_b/M04_pack_readme.docx",
        "Титульный лист пакета М04",
    ),
    ("M04", "document_pack.section_word", "app_b", "", "Заглушка раздела пакета М04"),
    ("M05", "training.training_journal_xlsx", "app_b", "", "Журнал инструктажей Excel"),
    ("M07", "timesheet.t13_xlsx", "app_b", "", "Табель Т-13 Excel"),
    ("M06", "curricula.program_word", "app_b", "", "Краткая выгрузка программы Word"),
    ("M06", "curricula.program_xlsx", "app_b", "", "Краткая выгрузка программы Excel"),
    ("M06", "curricula.internship_word", "app_b", "", "Краткая выгрузка стажировки Word"),
    ("M06", "curricula.internship_xlsx", "app_b", "", "Краткая выгрузка стажировки Excel"),
    ("M08", "medical.campaign_word", "app_b", "", "Краткая выгрузка медосмотра Word"),
    ("M08", "medical.campaign_xlsx", "app_b", "", "Краткая выгрузка медосмотра Excel"),
    ("M11", "sout.workplace_word", "app_b", "", "Краткая выгрузка СОУТ Word"),
    ("M11", "sout.workplace_xlsx", "app_b", "", "Краткая выгрузка СОУТ Excel"),
    ("M12", "ppe.issue_word", "app_b", "", "Краткая выгрузка выдачи СИЗ Word"),
    ("M12", "ppe.issue_xlsx", "app_b", "", "Краткая выгрузка выдачи СИЗ Excel"),
    ("M09", "vaccination.event_word", "app_b", "", "Краткая выгрузка прививки Word"),
    ("M09", "vaccination.event_xlsx", "app_b", "", "Краткая выгрузка прививки Excel"),
    ("M10", "risk_assessment.card_word", "app_b", "", "Краткая выгрузка карты риска Word"),
    ("M10", "risk_assessment.card_xlsx", "app_b", "", "Краткая выгрузка карты риска Excel"),
    ("M15", "cockpit.summary_word", "app_b", "", "Краткая сводка пульта Word"),
]

LEGAL_DOCUMENT_VERSIONS = [
    ("policy", "1.0", "/legal/policy"),
    ("offer", "1.0", "/legal/offer"),
    ("personal_data", "1.0", "/legal/personal-data"),
]

MODULE_DELIVERABLES = [
    ("M01", "audit_report_word", "Отчёт Word", "audit.report_word"),
    ("M02", "prescription_word", "Предписание Word", "prescriptions.prescription_word"),
    ("M02", "prescription_xlsx", "Сводка предписания Excel", "prescriptions.prescription_xlsx"),
    ("M05", "training_journal_xlsx", "Журнал инструктажей Excel", "training.training_journal_xlsx"),
    ("M07", "t13_xlsx", "Табель Т-13 Excel", "timesheet.t13_xlsx"),
    ("M04", "document_pack_zip", "Пакет документов ZIP", "document_pack.archive_zip"),
    ("M04", "pack_readme_word", "Титул пакета Word", "document_pack.readme_word"),
    ("M04", "section_suot", "Раздел СУОТ", "document_pack.section_word"),
    ("M04", "section_training", "Раздел обучение и инструктажи", "document_pack.section_word"),
    ("M04", "section_medical", "Раздел медосмотры", "document_pack.section_word"),
    ("M04", "section_vaccination", "Раздел прививки", "document_pack.section_word"),
    ("M04", "section_ppe", "Раздел СИЗ", "document_pack.section_word"),
    (
        "M04",
        "section_ppe_input_control",
        "Инструкция входного контроля СИЗ",
        "document_pack.section_word",
    ),
    ("M04", "section_risks", "Раздел оценка профессиональных рисков", "document_pack.section_word"),
    ("M04", "section_dangerous_works", "Опасные работы (776н)", "document_pack.section_word"),
    ("M04", "section_fire", "Пожарная безопасность", "document_pack.section_word"),
    ("M04", "section_emergency", "ЧС и гражданская оборона", "document_pack.section_word"),
]


async def _ensure_reference_editions(session) -> dict[str, ReferenceEditionModel]:
    editions: dict[str, ReferenceEditionModel] = {}
    for code, version, source_uri in REFERENCE_EDITIONS:
        r = await session.execute(
            select(ReferenceEditionModel).where(
                ReferenceEditionModel.code == code,
                ReferenceEditionModel.version == version,
            )
        )
        row = r.scalar_one_or_none()
        if row is None:
            row = ReferenceEditionModel(code=code, version=version, source_uri=source_uri)
            session.add(row)
        editions[code] = row
    await session.flush()
    return editions


async def _ensure_document_templates(session, editions: dict[str, ReferenceEditionModel]) -> None:
    for module_code, template_code, edition_code, storage_key, title in DOCUMENT_TEMPLATES:
        edition_id = editions[edition_code].id if edition_code else None
        r = await session.execute(
            select(DocumentTemplateModel).where(
                DocumentTemplateModel.module_code == module_code,
                DocumentTemplateModel.template_code == template_code,
                DocumentTemplateModel.edition_id == edition_id,
            )
        )
        row = r.scalar_one_or_none()
        if row is None:
            session.add(
                DocumentTemplateModel(
                    module_code=module_code,
                    template_code=template_code,
                    edition_id=edition_id,
                    storage_key=storage_key,
                    title=title,
                )
            )
        elif not (row.storage_key or "").strip() and storage_key:
            row.storage_key = storage_key
            row.title = title or row.title


async def _ensure_legal_document_versions(session) -> None:
    for slug, version, url in LEGAL_DOCUMENT_VERSIONS:
        r = await session.execute(
            select(LegalDocumentVersionModel).where(
                LegalDocumentVersionModel.slug == slug,
                LegalDocumentVersionModel.version == version,
            )
        )
        if r.scalar_one_or_none() is None:
            session.add(LegalDocumentVersionModel(slug=slug, version=version, url=url))


async def _ensure_module_deliverables(session) -> None:
    for module_code, code, title, template_code in MODULE_DELIVERABLES:
        r = await session.execute(
            select(ModuleDeliverableModel).where(
                ModuleDeliverableModel.module_code == module_code,
                ModuleDeliverableModel.code == code,
            )
        )
        row = r.scalar_one_or_none()
        if row is None:
            session.add(
                ModuleDeliverableModel(
                    module_code=module_code,
                    code=code,
                    title=title,
                    template_code=template_code,
                )
            )
        elif template_code is not None and (row.template_code or "") != (template_code or ""):
            row.template_code = template_code


async def seed() -> None:
    async with session_maker() as session:
        existing = (await session.execute(select(TariffPlanModel))).scalars().first()
        if not existing:
            plans: dict[str, TariffPlanModel] = {}
            for code, name, limit, m, y, ext, rec, order in TARIFFS:
                p = TariffPlanModel(
                    code=code,
                    name=name,
                    org_limit=limit,
                    monthly_price=m,
                    yearly_price=y,
                    includes_extended_modules=ext,
                    is_recommended=rec,
                    sort_order=order,
                )
                session.add(p)
                plans[code] = p
            await session.flush()
            mods: dict[str, ModuleDefinitionModel] = {}
            for code, group, title, slug, is_ext in MODULES:
                m = ModuleDefinitionModel(
                    code=code,
                    group_key=group,
                    title=title,
                    slug=slug,
                    is_extended=is_ext,
                    public_description=f"Модуль {title}",
                )
                session.add(m)
                mods[code] = m
            await session.flush()
            for plan in plans.values():
                for mod in mods.values():
                    enabled = (not mod.is_extended) or plan.includes_extended_modules
                    session.add(
                        TariffModuleAccessModel(
                            tariff_plan_id=plan.id,
                            module_id=mod.id,
                            enabled=enabled,
                        )
                    )
            session.add(
                FaqEntryModel(
                    question="Сколько дней пробного доступа?",
                    answer_html="14 календарных дней.",
                )
            )
            print("Catalog seeded (tariffs, modules)")
        else:
            print("Catalog already seeded (tariffs skipped)")

        editions = await _ensure_reference_editions(session)
        await _ensure_legal_document_versions(session)
        await _ensure_document_templates(session, editions)
        await _ensure_module_deliverables(session)
        await session.commit()
        print("Legal docs, templates and deliverables up to date")


if __name__ == "__main__":
    asyncio.run(seed())
