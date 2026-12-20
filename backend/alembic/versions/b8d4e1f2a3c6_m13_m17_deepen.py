"""M13 incidents, M14 work permits, M16 OT plan/budget, M17 SFR

Revision ID: b8d4e1f2a3c6
Revises: b2c3d4e5f6a7
Create Date: 2026-12-11 16:00:00.000000

"""

from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision: str = "b8d4e1f2a3c6"
down_revision: Union[str, None] = "b2c3d4e5f6a7"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column(
        "incident_cases",
        sa.Column(
            "case_kind", sa.String(length=32), server_default="dangerous_situation", nullable=False
        ),
    )
    op.add_column(
        "incident_cases",
        sa.Column(
            "workflow_status", sa.String(length=32), server_default="registered", nullable=False
        ),
    )
    op.add_column("incident_cases", sa.Column("incident_date", sa.Date(), nullable=True))
    op.add_column(
        "incident_cases",
        sa.Column("severity", sa.String(length=16), server_default="low", nullable=False),
    )
    op.add_column("incident_cases", sa.Column("investigation_due_at", sa.DateTime(), nullable=True))
    op.add_column(
        "incident_cases",
        sa.Column("extension_count", sa.Integer(), server_default="0", nullable=False),
    )

    op.create_table(
        "incident_stages",
        sa.Column("case_id", sa.UUID(), nullable=False),
        sa.Column("stage_key", sa.String(length=64), nullable=False),
        sa.Column("title", sa.String(length=512), server_default="", nullable=False),
        sa.Column("sort_order", sa.Integer(), server_default="0", nullable=False),
        sa.Column("due_at", sa.DateTime(), nullable=True),
        sa.Column("completed_at", sa.DateTime(), nullable=True),
        sa.Column("is_urgent", sa.Boolean(), server_default=sa.text("false"), nullable=False),
        sa.Column("id", sa.UUID(), nullable=False),
        sa.Column("created_at", sa.DateTime(), nullable=False),
        sa.Column("updated_at", sa.DateTime(), nullable=False),
        sa.ForeignKeyConstraint(["case_id"], ["incident_cases.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("case_id", "stage_key", name="uq_incident_stages_case_key"),
    )
    op.create_index(
        op.f("ix_incident_stages_case_id"), "incident_stages", ["case_id"], unique=False
    )

    op.create_table(
        "incident_attachments",
        sa.Column("case_id", sa.UUID(), nullable=False),
        sa.Column("file_id", sa.UUID(), nullable=False),
        sa.Column("caption", sa.String(length=512), server_default="", nullable=False),
        sa.Column("id", sa.UUID(), nullable=False),
        sa.Column("created_at", sa.DateTime(), nullable=False),
        sa.Column("updated_at", sa.DateTime(), nullable=False),
        sa.ForeignKeyConstraint(["case_id"], ["incident_cases.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["file_id"], ["files.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(
        op.f("ix_incident_attachments_case_id"), "incident_attachments", ["case_id"], unique=False
    )

    op.add_column(
        "work_permits",
        sa.Column("template_kind", sa.String(length=32), server_default="general", nullable=False),
    )
    op.add_column(
        "work_permits",
        sa.Column("workflow_status", sa.String(length=32), server_default="draft", nullable=False),
    )
    op.add_column("work_permits", sa.Column("valid_from", sa.Date(), nullable=True))
    op.add_column("work_permits", sa.Column("valid_until", sa.Date(), nullable=True))
    op.add_column("work_permits", sa.Column("copy_of_permit_id", sa.UUID(), nullable=True))
    op.create_foreign_key(
        "fk_work_permits_copy_of",
        "work_permits",
        "work_permits",
        ["copy_of_permit_id"],
        ["id"],
        ondelete="SET NULL",
    )

    op.create_table(
        "work_permit_participants",
        sa.Column("permit_id", sa.UUID(), nullable=False),
        sa.Column("employee_id", sa.UUID(), nullable=False),
        sa.Column("role", sa.String(length=32), server_default="executor", nullable=False),
        sa.Column("training_ok", sa.Boolean(), nullable=True),
        sa.Column("medical_ok", sa.Boolean(), nullable=True),
        sa.Column("ppe_ok", sa.Boolean(), nullable=True),
        sa.Column("id", sa.UUID(), nullable=False),
        sa.Column("created_at", sa.DateTime(), nullable=False),
        sa.Column("updated_at", sa.DateTime(), nullable=False),
        sa.ForeignKeyConstraint(["employee_id"], ["employees.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["permit_id"], ["work_permits.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("permit_id", "employee_id", "role", name="uq_work_permit_participants"),
    )
    op.create_index(
        op.f("ix_work_permit_participants_permit_id"),
        "work_permit_participants",
        ["permit_id"],
        unique=False,
    )

    op.create_table(
        "ot_annual_plans",
        sa.Column("organization_id", sa.UUID(), nullable=False),
        sa.Column("owner_user_id", sa.UUID(), nullable=False),
        sa.Column("title", sa.String(length=512), nullable=False),
        sa.Column("status", sa.String(length=64), server_default="active", nullable=False),
        sa.Column(
            "payload",
            postgresql.JSONB(astext_type=sa.Text()),
            server_default="{}",
            nullable=False,
        ),
        sa.Column("plan_year", sa.Integer(), nullable=False),
        sa.Column("id", sa.UUID(), nullable=False),
        sa.Column("created_at", sa.DateTime(), nullable=False),
        sa.Column("updated_at", sa.DateTime(), nullable=False),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint(
            "organization_id",
            "owner_user_id",
            "plan_year",
            name="uq_ot_annual_plans_org_year",
        ),
    )
    op.create_index(
        op.f("ix_ot_annual_plans_organization_id"),
        "ot_annual_plans",
        ["organization_id"],
        unique=False,
    )
    op.create_index(
        op.f("ix_ot_annual_plans_owner_user_id"),
        "ot_annual_plans",
        ["owner_user_id"],
        unique=False,
    )

    op.add_column("ot_plan_items", sa.Column("annual_plan_id", sa.UUID(), nullable=True))
    op.add_column(
        "ot_plan_items",
        sa.Column("source_type", sa.String(length=32), server_default="manual", nullable=False),
    )
    op.add_column("ot_plan_items", sa.Column("source_id", sa.UUID(), nullable=True))
    op.add_column(
        "ot_plan_items",
        sa.Column("item_status", sa.String(length=32), server_default="planned", nullable=False),
    )
    op.add_column("ot_plan_items", sa.Column("due_date", sa.Date(), nullable=True))
    op.add_column("ot_plan_items", sa.Column("responsible_employee_id", sa.UUID(), nullable=True))
    op.add_column("ot_plan_items", sa.Column("confirmation_file_id", sa.UUID(), nullable=True))
    op.create_foreign_key(
        "fk_ot_plan_items_annual_plan",
        "ot_plan_items",
        "ot_annual_plans",
        ["annual_plan_id"],
        ["id"],
        ondelete="CASCADE",
    )
    op.create_foreign_key(
        "fk_ot_plan_items_responsible",
        "ot_plan_items",
        "employees",
        ["responsible_employee_id"],
        ["id"],
        ondelete="SET NULL",
    )
    op.create_foreign_key(
        "fk_ot_plan_items_confirmation_file",
        "ot_plan_items",
        "files",
        ["confirmation_file_id"],
        ["id"],
        ondelete="SET NULL",
    )

    op.create_table(
        "ot_budget_lines",
        sa.Column("annual_plan_id", sa.UUID(), nullable=False),
        sa.Column("category", sa.String(length=128), nullable=False),
        sa.Column("planned_amount_kopecks", sa.Integer(), server_default="0", nullable=False),
        sa.Column("actual_amount_kopecks", sa.Integer(), server_default="0", nullable=False),
        sa.Column("id", sa.UUID(), nullable=False),
        sa.Column("created_at", sa.DateTime(), nullable=False),
        sa.Column("updated_at", sa.DateTime(), nullable=False),
        sa.ForeignKeyConstraint(["annual_plan_id"], ["ot_annual_plans.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("annual_plan_id", "category", name="uq_ot_budget_lines_plan_category"),
    )
    op.create_index(
        op.f("ix_ot_budget_lines_annual_plan_id"),
        "ot_budget_lines",
        ["annual_plan_id"],
        unique=False,
    )

    op.add_column("sfr_year_cases", sa.Column("fiscal_year", sa.Integer(), nullable=True))
    op.add_column(
        "sfr_year_cases",
        sa.Column(
            "calculation_mode", sa.String(length=32), server_default="rate_20", nullable=False
        ),
    )
    op.add_column(
        "sfr_year_cases",
        sa.Column("payroll_fund_kopecks", sa.Integer(), server_default="0", nullable=False),
    )
    op.add_column(
        "sfr_year_cases",
        sa.Column("calculated_limit_kopecks", sa.Integer(), server_default="0", nullable=False),
    )
    op.add_column(
        "sfr_year_cases",
        sa.Column("used_amount_kopecks", sa.Integer(), server_default="0", nullable=False),
    )
    op.add_column("sfr_year_cases", sa.Column("report_deadline", sa.Date(), nullable=True))

    op.create_table(
        "sfr_activities",
        sa.Column("code", sa.String(length=32), nullable=False),
        sa.Column("title", sa.String(length=512), nullable=False),
        sa.Column("norm_ref", sa.String(length=64), server_default="", nullable=False),
        sa.Column("is_active", sa.Boolean(), server_default=sa.text("true"), nullable=False),
        sa.Column("id", sa.UUID(), nullable=False),
        sa.Column("created_at", sa.DateTime(), nullable=False),
        sa.Column("updated_at", sa.DateTime(), nullable=False),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("code"),
    )

    op.create_table(
        "sfr_expense_transfers",
        sa.Column("case_id", sa.UUID(), nullable=False),
        sa.Column("source_module", sa.String(length=32), nullable=False),
        sa.Column("source_record_id", sa.UUID(), nullable=True),
        sa.Column("amount_kopecks", sa.Integer(), nullable=False),
        sa.Column("note", sa.String(length=512), server_default="", nullable=False),
        sa.Column("id", sa.UUID(), nullable=False),
        sa.Column("created_at", sa.DateTime(), nullable=False),
        sa.Column("updated_at", sa.DateTime(), nullable=False),
        sa.ForeignKeyConstraint(["case_id"], ["sfr_year_cases.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(
        op.f("ix_sfr_expense_transfers_case_id"),
        "sfr_expense_transfers",
        ["case_id"],
        unique=False,
    )


def downgrade() -> None:
    op.drop_index(op.f("ix_sfr_expense_transfers_case_id"), table_name="sfr_expense_transfers")
    op.drop_table("sfr_expense_transfers")
    op.drop_table("sfr_activities")

    op.drop_column("sfr_year_cases", "report_deadline")
    op.drop_column("sfr_year_cases", "used_amount_kopecks")
    op.drop_column("sfr_year_cases", "calculated_limit_kopecks")
    op.drop_column("sfr_year_cases", "payroll_fund_kopecks")
    op.drop_column("sfr_year_cases", "calculation_mode")
    op.drop_column("sfr_year_cases", "fiscal_year")

    op.drop_index(op.f("ix_ot_budget_lines_annual_plan_id"), table_name="ot_budget_lines")
    op.drop_table("ot_budget_lines")

    op.drop_constraint("fk_ot_plan_items_confirmation_file", "ot_plan_items", type_="foreignkey")
    op.drop_constraint("fk_ot_plan_items_responsible", "ot_plan_items", type_="foreignkey")
    op.drop_constraint("fk_ot_plan_items_annual_plan", "ot_plan_items", type_="foreignkey")
    op.drop_column("ot_plan_items", "confirmation_file_id")
    op.drop_column("ot_plan_items", "responsible_employee_id")
    op.drop_column("ot_plan_items", "due_date")
    op.drop_column("ot_plan_items", "item_status")
    op.drop_column("ot_plan_items", "source_id")
    op.drop_column("ot_plan_items", "source_type")
    op.drop_column("ot_plan_items", "annual_plan_id")

    op.drop_index(op.f("ix_ot_annual_plans_owner_user_id"), table_name="ot_annual_plans")
    op.drop_index(op.f("ix_ot_annual_plans_organization_id"), table_name="ot_annual_plans")
    op.drop_table("ot_annual_plans")

    op.drop_index(
        op.f("ix_work_permit_participants_permit_id"), table_name="work_permit_participants"
    )
    op.drop_table("work_permit_participants")

    op.drop_constraint("fk_work_permits_copy_of", "work_permits", type_="foreignkey")
    op.drop_column("work_permits", "copy_of_permit_id")
    op.drop_column("work_permits", "valid_until")
    op.drop_column("work_permits", "valid_from")
    op.drop_column("work_permits", "workflow_status")
    op.drop_column("work_permits", "template_kind")

    op.drop_index(op.f("ix_incident_attachments_case_id"), table_name="incident_attachments")
    op.drop_table("incident_attachments")

    op.drop_index(op.f("ix_incident_stages_case_id"), table_name="incident_stages")
    op.drop_table("incident_stages")

    op.drop_column("incident_cases", "extension_count")
    op.drop_column("incident_cases", "investigation_due_at")
    op.drop_column("incident_cases", "severity")
    op.drop_column("incident_cases", "incident_date")
    op.drop_column("incident_cases", "workflow_status")
    op.drop_column("incident_cases", "case_kind")
