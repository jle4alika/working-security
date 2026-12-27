"""ORM-модели платформы и модулей М01–М21."""

from __future__ import annotations

import uuid
from datetime import date, datetime
from typing import Any

from pgvector.sqlalchemy import Vector
from sqlalchemy import Boolean, Date, DateTime, ForeignKey, Integer, String, Text, UniqueConstraint
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.orm import Mapped, mapped_column

from infrastructure.postgres.base import UUIDBase


class UserProfileModel(UUIDBase):
    __tablename__ = "user_profiles"

    user_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), unique=True, index=True)
    full_name: Mapped[str] = mapped_column(String(255), default="")
    job_title: Mapped[str] = mapped_column(String(255), default="")
    birth_day: Mapped[int | None] = mapped_column(Integer, nullable=True)
    birth_month: Mapped[int | None] = mapped_column(Integer, nullable=True)
    mailing_opt_in: Mapped[bool] = mapped_column(Boolean, default=True)
    is_operator: Mapped[bool] = mapped_column(Boolean, default=False)


class DataSubjectRequestModel(UUIDBase):
    __tablename__ = "data_subject_requests"

    kind: Mapped[str] = mapped_column(String(64))
    contact_email: Mapped[str] = mapped_column(String(255))
    body_text: Mapped[str] = mapped_column(Text, default="")
    status: Mapped[str] = mapped_column(String(32), default="new")
    sla_due_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=False), nullable=True)


class AuditLogModel(UUIDBase):
    __tablename__ = "audit_log"

    actor_user_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), index=True)
    action: Mapped[str] = mapped_column(String(128))
    entity_type: Mapped[str] = mapped_column(String(64))
    entity_id: Mapped[str | None] = mapped_column(String(64), nullable=True)
    payload: Mapped[dict[str, Any]] = mapped_column(JSONB, default=dict)


class ConsentRecordModel(UUIDBase):
    __tablename__ = "consent_records"

    user_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), index=True)
    consent_type: Mapped[str] = mapped_column(String(64))
    document_version_id: Mapped[uuid.UUID | None] = mapped_column(UUID(as_uuid=True), nullable=True)
    accepted_at: Mapped[datetime] = mapped_column(DateTime(timezone=False))


class OrganizationModel(UUIDBase):
    __tablename__ = "organizations"

    owner_user_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), index=True)
    name: Mapped[str] = mapped_column(String(512))
    status: Mapped[str] = mapped_column(String(32), default="active")
    details: Mapped[dict[str, Any]] = mapped_column(JSONB, default=dict)


class UserActiveOrganizationModel(UUIDBase):
    __tablename__ = "user_active_organizations"

    user_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), unique=True)
    organization_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True))


class TariffPlanModel(UUIDBase):
    __tablename__ = "tariff_plans"

    code: Mapped[str] = mapped_column(String(32), unique=True)
    name: Mapped[str] = mapped_column(String(128))
    org_limit: Mapped[int | None] = mapped_column(Integer, nullable=True)
    monthly_price: Mapped[int] = mapped_column(Integer)
    yearly_price: Mapped[int] = mapped_column(Integer)
    includes_extended_modules: Mapped[bool] = mapped_column(Boolean, default=False)
    is_recommended: Mapped[bool] = mapped_column(Boolean, default=False)
    sort_order: Mapped[int] = mapped_column(Integer, default=0)


class ModuleDefinitionModel(UUIDBase):
    __tablename__ = "module_definitions"

    code: Mapped[str] = mapped_column(String(8), unique=True)
    group_key: Mapped[str] = mapped_column(String(64))
    title: Mapped[str] = mapped_column(String(255))
    slug: Mapped[str] = mapped_column(String(64), unique=True)
    is_extended: Mapped[bool] = mapped_column(Boolean, default=False)
    public_description: Mapped[str] = mapped_column(Text, default="")


class TariffModuleAccessModel(UUIDBase):
    __tablename__ = "tariff_module_access"
    __table_args__ = (UniqueConstraint("tariff_plan_id", "module_id"),)

    tariff_plan_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("tariff_plans.id")
    )
    module_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("module_definitions.id")
    )
    enabled: Mapped[bool] = mapped_column(Boolean, default=True)


class FaqEntryModel(UUIDBase):
    __tablename__ = "faq_entries"

    question: Mapped[str] = mapped_column(Text)
    answer_html: Mapped[str] = mapped_column(Text)
    sort_order: Mapped[int] = mapped_column(Integer, default=0)


class SubscriptionModel(UUIDBase):
    __tablename__ = "subscriptions"

    user_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), unique=True, index=True)
    tariff_code: Mapped[str] = mapped_column(String(32))
    status: Mapped[str] = mapped_column(String(32), default="trial")
    period_start: Mapped[datetime | None] = mapped_column(DateTime(timezone=False), nullable=True)
    period_end: Mapped[datetime | None] = mapped_column(DateTime(timezone=False), nullable=True)
    billing_period: Mapped[str] = mapped_column(String(16), default="month")
    pending_tariff_code: Mapped[str | None] = mapped_column(String(32), nullable=True)


class TrialEntitlementModel(UUIDBase):
    __tablename__ = "trial_entitlements"

    user_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), unique=True)
    started_at: Mapped[datetime] = mapped_column(DateTime(timezone=False))
    ends_at: Mapped[datetime] = mapped_column(DateTime(timezone=False))
    selected_module_code: Mapped[str | None] = mapped_column(String(8), nullable=True)


class PaymentModel(UUIDBase):
    __tablename__ = "payments"

    user_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), index=True)
    external_id: Mapped[str] = mapped_column(String(128), unique=True)
    amount: Mapped[int] = mapped_column(Integer)
    status: Mapped[str] = mapped_column(String(32))
    tariff_code: Mapped[str] = mapped_column(String(32))
    billing_period: Mapped[str] = mapped_column(String(16))


class ConnectionRequestModel(UUIDBase):
    __tablename__ = "connection_requests"

    lead_kind: Mapped[str] = mapped_column(String(32), default="connection")
    tariff_preset: Mapped[str | None] = mapped_column(String(32), nullable=True)
    contact_email: Mapped[str] = mapped_column(String(255))
    contact_phone: Mapped[str] = mapped_column(String(64), default="")
    payload: Mapped[dict[str, Any]] = mapped_column(JSONB, default=dict)
    status: Mapped[str] = mapped_column(String(32), default="new")


class SpecialTariffApplicationModel(UUIDBase):
    __tablename__ = "special_tariff_applications"

    contact_email: Mapped[str] = mapped_column(String(255))
    contact_phone: Mapped[str] = mapped_column(String(64), default="")
    basis_type: Mapped[str] = mapped_column(String(64), default="")
    basis_reference: Mapped[str] = mapped_column(String(255), default="")
    status: Mapped[str] = mapped_column(String(32), default="new")
    payload: Mapped[dict[str, Any]] = mapped_column(JSONB, default=dict)


class LegalDocumentVersionModel(UUIDBase):
    __tablename__ = "legal_document_versions"

    slug: Mapped[str] = mapped_column(String(64), index=True)
    version: Mapped[str] = mapped_column(String(32))
    url: Mapped[str] = mapped_column(String(512), default="")


class ExamAttemptModel(UUIDBase):
    __tablename__ = "exam_attempts"

    exam_session_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("exam_sessions.id", ondelete="CASCADE"),
        index=True,
    )
    organization_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), index=True)
    learner_name: Mapped[str] = mapped_column(String(255))
    status: Mapped[str] = mapped_column(String(32), default="in_progress")
    payload: Mapped[dict[str, Any]] = mapped_column(JSONB, default=dict)


class CourseDialogStateModel(UUIDBase):
    __tablename__ = "course_dialog_states"

    course_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("chatbot_courses.id", ondelete="CASCADE"),
        index=True,
    )
    organization_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), index=True)
    share_token: Mapped[str] = mapped_column(String(64), index=True)
    learner_name: Mapped[str] = mapped_column(String(255), default="")
    step_index: Mapped[int] = mapped_column(Integer, default=0)
    payload: Mapped[dict[str, Any]] = mapped_column(JSONB, default=dict)


class FileObjectModel(UUIDBase):
    __tablename__ = "files"

    organization_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True), nullable=True, index=True
    )
    owner_user_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), index=True)
    storage_key: Mapped[str] = mapped_column(String(512))
    mime_type: Mapped[str] = mapped_column(String(128))
    size_bytes: Mapped[int] = mapped_column(Integer, default=0)


class ReferenceEditionModel(UUIDBase):
    __tablename__ = "reference_editions"
    __table_args__ = (
        UniqueConstraint("code", "version", name="uq_reference_editions_code_version"),
    )

    code: Mapped[str] = mapped_column(String(64))
    version: Mapped[str] = mapped_column(String(32))
    published_at: Mapped[date | None] = mapped_column(Date, nullable=True)
    source_uri: Mapped[str | None] = mapped_column(String(512), nullable=True)


class DocumentTemplateModel(UUIDBase):
    """Реестр форм приложения Б (связь модуля, кода шаблона и файла на диске)."""

    __tablename__ = "document_templates"
    __table_args__ = (
        UniqueConstraint(
            "module_code",
            "template_code",
            "edition_id",
            name="uq_document_templates_module_template_edition",
        ),
    )

    module_code: Mapped[str] = mapped_column(String(8), index=True)
    template_code: Mapped[str] = mapped_column(String(128))
    edition_id: Mapped[uuid.UUID | None] = mapped_column(UUID(as_uuid=True), nullable=True)
    storage_key: Mapped[str] = mapped_column(String(512), default="")
    title: Mapped[str] = mapped_column(String(255), default="")


class ModuleDeliverableModel(UUIDBase):
    """Чеклист видов документов модуля для приёмки §7.1."""

    __tablename__ = "module_deliverables"
    __table_args__ = (
        UniqueConstraint("module_code", "code", name="uq_module_deliverables_module_code"),
    )

    module_code: Mapped[str] = mapped_column(String(8), index=True)
    code: Mapped[str] = mapped_column(String(64))
    title: Mapped[str] = mapped_column(String(255), default="")
    template_code: Mapped[str | None] = mapped_column(String(128), nullable=True)


class ConfigRuleModel(UUIDBase):
    __tablename__ = "config_rules"

    rule_key: Mapped[str] = mapped_column(String(128), index=True)
    edition_id: Mapped[uuid.UUID | None] = mapped_column(UUID(as_uuid=True), nullable=True)
    value: Mapped[dict[str, Any]] = mapped_column(JSONB, default=dict)


class PublicShareTokenModel(UUIDBase):
    __tablename__ = "public_share_tokens"

    token: Mapped[str] = mapped_column(String(64), unique=True, index=True)
    resource_type: Mapped[str] = mapped_column(String(64))
    resource_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True))
    expires_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=False), nullable=True)


class DepartmentModel(UUIDBase):
    __tablename__ = "departments"

    organization_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), index=True)
    name: Mapped[str] = mapped_column(String(255))


class EmployeeModel(UUIDBase):
    __tablename__ = "employees"

    organization_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), index=True)
    department_id: Mapped[uuid.UUID | None] = mapped_column(UUID(as_uuid=True), nullable=True)
    full_name: Mapped[str] = mapped_column(String(255))
    position_title: Mapped[str] = mapped_column(String(255), default="")
    meta: Mapped[dict[str, Any]] = mapped_column(JSONB, default=dict)


class CockpitSnapshotModel(UUIDBase):
    __tablename__ = "cockpit_snapshots"

    user_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), unique=True, index=True)
    global_index: Mapped[int] = mapped_column(Integer, default=0)
    directions: Mapped[dict[str, Any]] = mapped_column(JSONB, default=dict)
    event_tasks: Mapped[list[dict[str, Any]]] = mapped_column(JSONB, default=list)


class AuditChecklistItemModel(UUIDBase):
    __tablename__ = "audit_checklist_items"

    edition_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("reference_editions.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )
    industry_block: Mapped[str] = mapped_column(String(128), default="")
    text: Mapped[str] = mapped_column(Text)
    penalties: Mapped[dict[str, Any]] = mapped_column(JSONB, default=dict)


class _OrgModuleItemMixin:
    organization_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), index=True)
    owner_user_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), index=True)
    title: Mapped[str] = mapped_column(String(512))
    status: Mapped[str] = mapped_column(String(64), default="active")
    payload: Mapped[dict[str, Any]] = mapped_column(JSONB, default=dict)


class AuditInspectionModel(_OrgModuleItemMixin, UUIDBase):
    __tablename__ = "audit_inspections"
    __table_args__ = (
        UniqueConstraint("organization_id", "client_id", name="uq_audit_inspections_org_client"),
    )

    client_id: Mapped[str | None] = mapped_column(String(64), nullable=True, index=True)


class AuditItemResultModel(UUIDBase):
    __tablename__ = "audit_item_results"
    __table_args__ = (
        UniqueConstraint(
            "inspection_id", "client_id", name="uq_audit_item_results_inspection_client"
        ),
    )

    inspection_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("audit_inspections.id", ondelete="CASCADE"),
        index=True,
    )
    checklist_item_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("audit_checklist_items.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )
    client_id: Mapped[str | None] = mapped_column(String(64), nullable=True)
    answer: Mapped[str] = mapped_column(String(64), default="")
    legal_basis: Mapped[str] = mapped_column(Text, default="")
    penalties: Mapped[dict[str, Any]] = mapped_column(JSONB, default=dict)
    photo_file_ids: Mapped[list[Any]] = mapped_column(JSONB, default=list)


class ViolationRemediationPlanModel(UUIDBase):
    __tablename__ = "violation_remediation_plans"

    inspection_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("audit_inspections.id", ondelete="CASCADE"),
        unique=True,
        index=True,
    )
    status: Mapped[str] = mapped_column(String(64), default="draft")
    payload: Mapped[dict[str, Any]] = mapped_column(JSONB, default=dict)


class PrescriptionRoundModel(_OrgModuleItemMixin, UUIDBase):
    __tablename__ = "prescription_rounds"

    stage: Mapped[str] = mapped_column(String(16), default="I")
    audit_inspection_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("audit_inspections.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )


class PrescriptionViolationModel(UUIDBase):
    __tablename__ = "prescription_violations"

    round_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("prescription_rounds.id", ondelete="CASCADE"),
        index=True,
    )
    checklist_item_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("audit_checklist_items.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )
    responsible_employee_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("employees.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )
    department_name: Mapped[str] = mapped_column(String(255), default="")
    measure: Mapped[str] = mapped_column(Text, default="")
    due_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    remediated_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=False), nullable=True)


class InstructionProjectModel(_OrgModuleItemMixin, UUIDBase):
    __tablename__ = "instruction_projects"

    workflow_status: Mapped[str] = mapped_column(String(32), default="draft")
    published_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=False), nullable=True)
    review_due_date: Mapped[date | None] = mapped_column(Date, nullable=True)


class DocumentPackRunModel(_OrgModuleItemMixin, UUIDBase):
    __tablename__ = "document_pack_runs"


class TrainingSessionModel(_OrgModuleItemMixin, UUIDBase):
    __tablename__ = "training_sessions"


class CurriculumProgramModel(_OrgModuleItemMixin, UUIDBase):
    __tablename__ = "curriculum_programs"

    program_type: Mapped[str] = mapped_column(String(32), default="")
    workflow_status: Mapped[str] = mapped_column(String(32), default="draft")
    total_hours: Mapped[int] = mapped_column(Integer, default=0)
    practice_percent: Mapped[int] = mapped_column(Integer, default=0)


class InternshipOrderModel(_OrgModuleItemMixin, UUIDBase):
    __tablename__ = "internship_orders"

    program_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("curriculum_programs.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )
    employee_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("employees.id", ondelete="CASCADE"),
        index=True,
    )
    required_shifts: Mapped[int] = mapped_column(Integer, default=2)


class TimesheetMonthModel(_OrgModuleItemMixin, UUIDBase):
    __tablename__ = "timesheet_months"

    year: Mapped[int | None] = mapped_column(Integer, nullable=True)
    month: Mapped[int | None] = mapped_column(Integer, nullable=True)


class TimesheetDayCellModel(UUIDBase):
    __tablename__ = "timesheet_day_cells"
    __table_args__ = (
        UniqueConstraint(
            "organization_id",
            "employee_id",
            "cell_date",
            name="uq_timesheet_day_cells_org_emp_date",
        ),
    )

    organization_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), index=True)
    employee_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("employees.id", ondelete="CASCADE"),
        index=True,
    )
    cell_date: Mapped[date] = mapped_column(Date, index=True)
    time_code: Mapped[str] = mapped_column(String(16), default="")
    blocks_training: Mapped[bool] = mapped_column(Boolean, default=False)


class MedicalCampaignModel(_OrgModuleItemMixin, UUIDBase):
    __tablename__ = "medical_campaigns"

    campaign_year: Mapped[int | None] = mapped_column(Integer, nullable=True)
    campaign_kind: Mapped[str] = mapped_column(String(64), default="periodic")
    workflow_status: Mapped[str] = mapped_column(String(32), default="draft")


class VaccinationEventModel(_OrgModuleItemMixin, UUIDBase):
    __tablename__ = "vaccination_events"

    employee_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("employees.id", ondelete="CASCADE"),
        nullable=True,
        index=True,
    )
    vaccine_code: Mapped[str] = mapped_column(String(64), default="")
    event_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    record_status: Mapped[str] = mapped_column(String(32), default="due")
    next_due_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    dose_number: Mapped[int | None] = mapped_column(Integer, nullable=True)
    schedule_year: Mapped[int | None] = mapped_column(Integer, nullable=True)


class RiskCardModel(_OrgModuleItemMixin, UUIDBase):
    __tablename__ = "risk_cards"

    position_title: Mapped[str] = mapped_column(String(255), default="")
    hazard_code: Mapped[str] = mapped_column(String(64), default="")
    severity: Mapped[int] = mapped_column(Integer, default=1)
    probability: Mapped[int] = mapped_column(Integer, default=1)
    residual_severity: Mapped[int | None] = mapped_column(Integer, nullable=True)
    residual_probability: Mapped[int | None] = mapped_column(Integer, nullable=True)
    control_measures: Mapped[list[Any]] = mapped_column(JSONB, default=list)


class SoutWorkplaceModel(_OrgModuleItemMixin, UUIDBase):
    __tablename__ = "sout_workplaces"
    __table_args__ = (
        UniqueConstraint(
            "organization_id",
            "workplace_number",
            name="uq_sout_workplaces_org_number",
        ),
    )

    workplace_number: Mapped[str] = mapped_column(String(64), default="")
    factor_group: Mapped[int | None] = mapped_column(Integer, nullable=True)
    assessment_class: Mapped[int | None] = mapped_column(Integer, nullable=True)
    employee_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("employees.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )


class SoutImportJobModel(UUIDBase):
    __tablename__ = "sout_import_jobs"

    organization_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), index=True)
    owner_user_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), index=True)
    title: Mapped[str] = mapped_column(String(512))
    status: Mapped[str] = mapped_column(String(64), default="mapping")
    source_type: Mapped[str] = mapped_column(String(32), default="")
    column_mapping: Mapped[dict[str, Any]] = mapped_column(JSONB, default=dict)
    payload: Mapped[dict[str, Any]] = mapped_column(JSONB, default=dict)


class EmployeeImportJobModel(UUIDBase):
    __tablename__ = "employee_import_jobs"

    organization_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), index=True)
    owner_user_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), index=True)
    title: Mapped[str] = mapped_column(String(512))
    status: Mapped[str] = mapped_column(String(64), default="pending")
    source_type: Mapped[str] = mapped_column(String(32), default="1c_zup")
    payload: Mapped[dict[str, Any]] = mapped_column(JSONB, default=dict)


class ReferenceImportJobModel(UUIDBase):
    """Admin job импорта справочников приложений Б/Г."""

    __tablename__ = "reference_import_jobs"

    actor_user_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), index=True)
    kind: Mapped[str] = mapped_column(String(64), index=True)
    edition_id: Mapped[uuid.UUID | None] = mapped_column(UUID(as_uuid=True), nullable=True)
    status: Mapped[str] = mapped_column(String(64), default="pending")
    errors: Mapped[list[Any]] = mapped_column(JSONB, default=list)
    stats: Mapped[dict[str, Any]] = mapped_column(JSONB, default=dict)
    payload: Mapped[dict[str, Any]] = mapped_column(JSONB, default=dict)


class PpeIssueModel(_OrgModuleItemMixin, UUIDBase):
    __tablename__ = "ppe_issues"

    employee_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("employees.id", ondelete="CASCADE"),
        nullable=True,
        index=True,
    )
    etn_profession_code: Mapped[str] = mapped_column(String(64), default="")
    ppe_norm_code: Mapped[str] = mapped_column(String(64), default="")
    issue_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    wear_days: Mapped[int] = mapped_column(Integer, default=0)
    size_label: Mapped[str] = mapped_column(String(32), default="")
    source_risk_card_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("risk_cards.id", ondelete="SET NULL"),
        nullable=True,
    )
    replacement_due_date: Mapped[date | None] = mapped_column(Date, nullable=True)


class IncidentCaseModel(_OrgModuleItemMixin, UUIDBase):
    __tablename__ = "incident_cases"

    case_kind: Mapped[str] = mapped_column(String(32), default="dangerous_situation")
    workflow_status: Mapped[str] = mapped_column(String(32), default="registered")
    incident_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    severity: Mapped[str] = mapped_column(String(16), default="low")
    investigation_due_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=False), nullable=True
    )
    extension_count: Mapped[int] = mapped_column(Integer, default=0)


class IncidentStageModel(UUIDBase):
    __tablename__ = "incident_stages"
    __table_args__ = (UniqueConstraint("case_id", "stage_key", name="uq_incident_stages_case_key"),)

    case_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("incident_cases.id", ondelete="CASCADE"),
        index=True,
    )
    stage_key: Mapped[str] = mapped_column(String(64))
    title: Mapped[str] = mapped_column(String(512), default="")
    sort_order: Mapped[int] = mapped_column(Integer, default=0)
    due_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=False), nullable=True)
    completed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=False), nullable=True)
    is_urgent: Mapped[bool] = mapped_column(Boolean, default=False)


class IncidentAttachmentModel(UUIDBase):
    __tablename__ = "incident_attachments"

    case_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("incident_cases.id", ondelete="CASCADE"),
        index=True,
    )
    file_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("files.id", ondelete="CASCADE"),
    )
    caption: Mapped[str] = mapped_column(String(512), default="")


class WorkPermitModel(_OrgModuleItemMixin, UUIDBase):
    __tablename__ = "work_permits"

    template_kind: Mapped[str] = mapped_column(String(32), default="general")
    workflow_status: Mapped[str] = mapped_column(String(32), default="draft")
    valid_from: Mapped[date | None] = mapped_column(Date, nullable=True)
    valid_until: Mapped[date | None] = mapped_column(Date, nullable=True)
    copy_of_permit_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("work_permits.id", ondelete="SET NULL"),
        nullable=True,
    )


class WorkPermitParticipantModel(UUIDBase):
    __tablename__ = "work_permit_participants"
    __table_args__ = (
        UniqueConstraint("permit_id", "employee_id", "role", name="uq_work_permit_participants"),
    )

    permit_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("work_permits.id", ondelete="CASCADE"),
        index=True,
    )
    employee_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("employees.id", ondelete="CASCADE"),
    )
    role: Mapped[str] = mapped_column(String(32), default="executor")
    training_ok: Mapped[bool | None] = mapped_column(Boolean, nullable=True)
    medical_ok: Mapped[bool | None] = mapped_column(Boolean, nullable=True)
    ppe_ok: Mapped[bool | None] = mapped_column(Boolean, nullable=True)


class OtAnnualPlanModel(_OrgModuleItemMixin, UUIDBase):
    __tablename__ = "ot_annual_plans"
    __table_args__ = (
        UniqueConstraint(
            "organization_id",
            "owner_user_id",
            "plan_year",
            name="uq_ot_annual_plans_org_year",
        ),
    )

    plan_year: Mapped[int] = mapped_column(Integer)


class OtPlanItemModel(_OrgModuleItemMixin, UUIDBase):
    __tablename__ = "ot_plan_items"

    annual_plan_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("ot_annual_plans.id", ondelete="CASCADE"),
        nullable=True,
        index=True,
    )
    source_type: Mapped[str] = mapped_column(String(32), default="manual")
    source_id: Mapped[uuid.UUID | None] = mapped_column(UUID(as_uuid=True), nullable=True)
    item_status: Mapped[str] = mapped_column(String(32), default="planned")
    due_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    responsible_employee_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("employees.id", ondelete="SET NULL"),
        nullable=True,
    )
    confirmation_file_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("files.id", ondelete="SET NULL"),
        nullable=True,
    )


class OtBudgetLineModel(UUIDBase):
    __tablename__ = "ot_budget_lines"
    __table_args__ = (
        UniqueConstraint("annual_plan_id", "category", name="uq_ot_budget_lines_plan_category"),
    )

    annual_plan_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("ot_annual_plans.id", ondelete="CASCADE"),
        index=True,
    )
    category: Mapped[str] = mapped_column(String(128))
    planned_amount_kopecks: Mapped[int] = mapped_column(Integer, default=0)
    actual_amount_kopecks: Mapped[int] = mapped_column(Integer, default=0)


class SfrYearCaseModel(_OrgModuleItemMixin, UUIDBase):
    __tablename__ = "sfr_year_cases"

    fiscal_year: Mapped[int | None] = mapped_column(Integer, nullable=True)
    calculation_mode: Mapped[str] = mapped_column(String(32), default="rate_20")
    payroll_fund_kopecks: Mapped[int] = mapped_column(Integer, default=0)
    calculated_limit_kopecks: Mapped[int] = mapped_column(Integer, default=0)
    used_amount_kopecks: Mapped[int] = mapped_column(Integer, default=0)
    report_deadline: Mapped[date | None] = mapped_column(Date, nullable=True)


class SfrActivityModel(UUIDBase):
    __tablename__ = "sfr_activities"

    code: Mapped[str] = mapped_column(String(32), unique=True)
    title: Mapped[str] = mapped_column(String(512))
    norm_ref: Mapped[str] = mapped_column(String(64), default="")
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)


class SfrExpenseTransferModel(UUIDBase):
    __tablename__ = "sfr_expense_transfers"

    case_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("sfr_year_cases.id", ondelete="CASCADE"),
        index=True,
    )
    source_module: Mapped[str] = mapped_column(String(32))
    source_record_id: Mapped[uuid.UUID | None] = mapped_column(UUID(as_uuid=True), nullable=True)
    amount_kopecks: Mapped[int] = mapped_column(Integer)
    note: Mapped[str] = mapped_column(String(512), default="")


class PlantSiteModel(_OrgModuleItemMixin, UUIDBase):
    __tablename__ = "plant_sites"


class ExamSessionModel(_OrgModuleItemMixin, UUIDBase):
    __tablename__ = "exam_sessions"


class ChatbotCourseModel(_OrgModuleItemMixin, UUIDBase):
    __tablename__ = "chatbot_courses"


class EquipmentUnitModel(_OrgModuleItemMixin, UUIDBase):
    __tablename__ = "equipment_units"


class KnowledgeChunkModel(UUIDBase):
    __tablename__ = "knowledge_chunks"
    __table_args__ = (
        UniqueConstraint(
            "source", "source_id", "chunk_index", name="uq_knowledge_chunks_source_chunk"
        ),
    )

    source: Mapped[str] = mapped_column(String(128), index=True)
    source_id: Mapped[str] = mapped_column(String(255))
    chunk_index: Mapped[int] = mapped_column(Integer, default=0)
    content: Mapped[str] = mapped_column(Text)
    extra_metadata: Mapped[dict[str, Any]] = mapped_column("metadata", JSONB, default=dict)
    embedding: Mapped[list[float] | None] = mapped_column(Vector(1536), nullable=True)


class AgentMemoryModel(UUIDBase):
    __tablename__ = "agent_memory"

    organization_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True), nullable=True, index=True
    )
    user_key: Mapped[str] = mapped_column(String(128), default="")
    session_key: Mapped[str] = mapped_column(String(128), default="", index=True)
    scope: Mapped[str] = mapped_column(String(32), default="session")
    content: Mapped[str] = mapped_column(Text)
    extra_metadata: Mapped[dict[str, Any]] = mapped_column("metadata", JSONB, default=dict)


class AgentPromptTemplateModel(UUIDBase):
    __tablename__ = "agent_prompt_templates"
    __table_args__ = (
        UniqueConstraint("code", "version", name="uq_agent_prompt_templates_code_version"),
    )

    code: Mapped[str] = mapped_column(String(64), index=True)
    system_prompt: Mapped[str] = mapped_column(Text)
    version: Mapped[str] = mapped_column(String(32), default="1")
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
