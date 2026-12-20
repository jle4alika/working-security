"""M09 vaccination, M10 risks, M11 SOUT, M12 PPE deepen

Revision ID: c3d4e5f6a7b8
Revises: a9e1f2b3c4d5
Create Date: 2026-12-11 15:00:00.000000

"""

from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision: str = "c3d4e5f6a7b8"
down_revision: Union[str, None] = "a9e1f2b3c4d5"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column(
        "vaccination_events",
        sa.Column("employee_id", sa.UUID(), nullable=True),
    )
    op.add_column(
        "vaccination_events",
        sa.Column("vaccine_code", sa.String(length=64), server_default="", nullable=False),
    )
    op.add_column("vaccination_events", sa.Column("event_date", sa.Date(), nullable=True))
    op.add_column(
        "vaccination_events",
        sa.Column("record_status", sa.String(length=32), server_default="due", nullable=False),
    )
    op.add_column("vaccination_events", sa.Column("next_due_date", sa.Date(), nullable=True))
    op.add_column("vaccination_events", sa.Column("dose_number", sa.Integer(), nullable=True))
    op.add_column("vaccination_events", sa.Column("schedule_year", sa.Integer(), nullable=True))
    op.create_foreign_key(
        "fk_vaccination_events_employee_id",
        "vaccination_events",
        "employees",
        ["employee_id"],
        ["id"],
        ondelete="CASCADE",
    )
    op.create_index(
        op.f("ix_vaccination_events_employee_id"),
        "vaccination_events",
        ["employee_id"],
        unique=False,
    )

    op.add_column(
        "risk_cards",
        sa.Column("position_title", sa.String(length=255), server_default="", nullable=False),
    )
    op.add_column(
        "risk_cards",
        sa.Column("hazard_code", sa.String(length=64), server_default="", nullable=False),
    )
    op.add_column(
        "risk_cards",
        sa.Column("severity", sa.Integer(), server_default="1", nullable=False),
    )
    op.add_column(
        "risk_cards",
        sa.Column("probability", sa.Integer(), server_default="1", nullable=False),
    )
    op.add_column("risk_cards", sa.Column("residual_severity", sa.Integer(), nullable=True))
    op.add_column("risk_cards", sa.Column("residual_probability", sa.Integer(), nullable=True))
    op.add_column(
        "risk_cards",
        sa.Column(
            "control_measures",
            postgresql.JSONB(astext_type=sa.Text()),
            server_default="[]",
            nullable=False,
        ),
    )

    op.add_column(
        "sout_workplaces",
        sa.Column("workplace_number", sa.String(length=64), server_default="", nullable=False),
    )
    op.add_column("sout_workplaces", sa.Column("factor_group", sa.Integer(), nullable=True))
    op.add_column("sout_workplaces", sa.Column("assessment_class", sa.Integer(), nullable=True))
    op.add_column("sout_workplaces", sa.Column("employee_id", sa.UUID(), nullable=True))
    op.create_foreign_key(
        "fk_sout_workplaces_employee_id",
        "sout_workplaces",
        "employees",
        ["employee_id"],
        ["id"],
        ondelete="SET NULL",
    )
    op.create_index(
        op.f("ix_sout_workplaces_employee_id"),
        "sout_workplaces",
        ["employee_id"],
        unique=False,
    )
    op.create_unique_constraint(
        "uq_sout_workplaces_org_number",
        "sout_workplaces",
        ["organization_id", "workplace_number"],
    )

    op.create_table(
        "sout_import_jobs",
        sa.Column("organization_id", sa.UUID(), nullable=False),
        sa.Column("owner_user_id", sa.UUID(), nullable=False),
        sa.Column("title", sa.String(length=512), nullable=False),
        sa.Column("status", sa.String(length=64), server_default="mapping", nullable=False),
        sa.Column("source_type", sa.String(length=32), server_default="", nullable=False),
        sa.Column(
            "column_mapping",
            postgresql.JSONB(astext_type=sa.Text()),
            server_default="{}",
            nullable=False,
        ),
        sa.Column(
            "payload",
            postgresql.JSONB(astext_type=sa.Text()),
            server_default="{}",
            nullable=False,
        ),
        sa.Column("id", sa.UUID(), nullable=False),
        sa.Column("created_at", sa.DateTime(), nullable=False),
        sa.Column("updated_at", sa.DateTime(), nullable=False),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(
        op.f("ix_sout_import_jobs_organization_id"),
        "sout_import_jobs",
        ["organization_id"],
        unique=False,
    )
    op.create_index(
        op.f("ix_sout_import_jobs_owner_user_id"),
        "sout_import_jobs",
        ["owner_user_id"],
        unique=False,
    )

    op.add_column("ppe_issues", sa.Column("employee_id", sa.UUID(), nullable=True))
    op.add_column(
        "ppe_issues",
        sa.Column("etn_profession_code", sa.String(length=64), server_default="", nullable=False),
    )
    op.add_column(
        "ppe_issues",
        sa.Column("ppe_norm_code", sa.String(length=64), server_default="", nullable=False),
    )
    op.add_column("ppe_issues", sa.Column("issue_date", sa.Date(), nullable=True))
    op.add_column(
        "ppe_issues",
        sa.Column("wear_days", sa.Integer(), server_default="0", nullable=False),
    )
    op.add_column(
        "ppe_issues",
        sa.Column("size_label", sa.String(length=32), server_default="", nullable=False),
    )
    op.add_column("ppe_issues", sa.Column("source_risk_card_id", sa.UUID(), nullable=True))
    op.add_column("ppe_issues", sa.Column("replacement_due_date", sa.Date(), nullable=True))
    op.create_foreign_key(
        "fk_ppe_issues_employee_id",
        "ppe_issues",
        "employees",
        ["employee_id"],
        ["id"],
        ondelete="CASCADE",
    )
    op.create_foreign_key(
        "fk_ppe_issues_source_risk_card_id",
        "ppe_issues",
        "risk_cards",
        ["source_risk_card_id"],
        ["id"],
        ondelete="SET NULL",
    )
    op.create_index(op.f("ix_ppe_issues_employee_id"), "ppe_issues", ["employee_id"], unique=False)


def downgrade() -> None:
    op.drop_index(op.f("ix_ppe_issues_employee_id"), table_name="ppe_issues")
    op.drop_constraint("fk_ppe_issues_source_risk_card_id", "ppe_issues", type_="foreignkey")
    op.drop_constraint("fk_ppe_issues_employee_id", "ppe_issues", type_="foreignkey")
    op.drop_column("ppe_issues", "replacement_due_date")
    op.drop_column("ppe_issues", "source_risk_card_id")
    op.drop_column("ppe_issues", "size_label")
    op.drop_column("ppe_issues", "wear_days")
    op.drop_column("ppe_issues", "issue_date")
    op.drop_column("ppe_issues", "ppe_norm_code")
    op.drop_column("ppe_issues", "etn_profession_code")
    op.drop_column("ppe_issues", "employee_id")

    op.drop_index(op.f("ix_sout_import_jobs_owner_user_id"), table_name="sout_import_jobs")
    op.drop_index(op.f("ix_sout_import_jobs_organization_id"), table_name="sout_import_jobs")
    op.drop_table("sout_import_jobs")

    op.drop_constraint("uq_sout_workplaces_org_number", "sout_workplaces", type_="unique")
    op.drop_index(op.f("ix_sout_workplaces_employee_id"), table_name="sout_workplaces")
    op.drop_constraint("fk_sout_workplaces_employee_id", "sout_workplaces", type_="foreignkey")
    op.drop_column("sout_workplaces", "employee_id")
    op.drop_column("sout_workplaces", "assessment_class")
    op.drop_column("sout_workplaces", "factor_group")
    op.drop_column("sout_workplaces", "workplace_number")

    op.drop_column("risk_cards", "control_measures")
    op.drop_column("risk_cards", "residual_probability")
    op.drop_column("risk_cards", "residual_severity")
    op.drop_column("risk_cards", "probability")
    op.drop_column("risk_cards", "severity")
    op.drop_column("risk_cards", "hazard_code")
    op.drop_column("risk_cards", "position_title")

    op.drop_index(op.f("ix_vaccination_events_employee_id"), table_name="vaccination_events")
    op.drop_constraint("fk_vaccination_events_employee_id", "vaccination_events", type_="foreignkey")
    op.drop_column("vaccination_events", "schedule_year")
    op.drop_column("vaccination_events", "dose_number")
    op.drop_column("vaccination_events", "next_due_date")
    op.drop_column("vaccination_events", "record_status")
    op.drop_column("vaccination_events", "event_date")
    op.drop_column("vaccination_events", "vaccine_code")
    op.drop_column("vaccination_events", "employee_id")