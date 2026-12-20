"""M06 programs/internships, M07 day cells, M08 campaign workflow

Revision ID: f7a8b9c0d1e2
Revises: 6cdd49df593a
Create Date: 2026-12-11 14:20:00.000000

"""

from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision: str = "f7a8b9c0d1e2"
down_revision: Union[str, None] = "6cdd49df593a"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column(
        "curriculum_programs",
        sa.Column("program_type", sa.String(length=32), server_default="", nullable=False),
    )
    op.add_column(
        "curriculum_programs",
        sa.Column("workflow_status", sa.String(length=32), server_default="draft", nullable=False),
    )
    op.add_column(
        "curriculum_programs",
        sa.Column("total_hours", sa.Integer(), server_default="0", nullable=False),
    )
    op.add_column(
        "curriculum_programs",
        sa.Column("practice_percent", sa.Integer(), server_default="0", nullable=False),
    )

    op.add_column("timesheet_months", sa.Column("year", sa.Integer(), nullable=True))
    op.add_column("timesheet_months", sa.Column("month", sa.Integer(), nullable=True))

    op.create_table(
        "timesheet_day_cells",
        sa.Column("organization_id", sa.UUID(), nullable=False),
        sa.Column("employee_id", sa.UUID(), nullable=False),
        sa.Column("cell_date", sa.Date(), nullable=False),
        sa.Column("time_code", sa.String(length=16), server_default="", nullable=False),
        sa.Column("blocks_training", sa.Boolean(), server_default=sa.text("false"), nullable=False),
        sa.Column("id", sa.UUID(), nullable=False),
        sa.Column("created_at", sa.DateTime(), nullable=False),
        sa.Column("updated_at", sa.DateTime(), nullable=False),
        sa.ForeignKeyConstraint(["employee_id"], ["employees.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint(
            "organization_id",
            "employee_id",
            "cell_date",
            name="uq_timesheet_day_cells_org_emp_date",
        ),
    )
    op.create_index(
        op.f("ix_timesheet_day_cells_organization_id"),
        "timesheet_day_cells",
        ["organization_id"],
        unique=False,
    )
    op.create_index(
        op.f("ix_timesheet_day_cells_employee_id"),
        "timesheet_day_cells",
        ["employee_id"],
        unique=False,
    )
    op.create_index(
        op.f("ix_timesheet_day_cells_cell_date"),
        "timesheet_day_cells",
        ["cell_date"],
        unique=False,
    )

    op.create_table(
        "internship_orders",
        sa.Column("organization_id", sa.UUID(), nullable=False),
        sa.Column("owner_user_id", sa.UUID(), nullable=False),
        sa.Column("title", sa.String(length=512), nullable=False),
        sa.Column("status", sa.String(length=64), server_default="open", nullable=False),
        sa.Column(
            "payload",
            postgresql.JSONB(astext_type=sa.Text()),
            server_default="{}",
            nullable=False,
        ),
        sa.Column("program_id", sa.UUID(), nullable=True),
        sa.Column("employee_id", sa.UUID(), nullable=False),
        sa.Column("required_shifts", sa.Integer(), server_default="2", nullable=False),
        sa.Column("id", sa.UUID(), nullable=False),
        sa.Column("created_at", sa.DateTime(), nullable=False),
        sa.Column("updated_at", sa.DateTime(), nullable=False),
        sa.ForeignKeyConstraint(["employee_id"], ["employees.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["program_id"], ["curriculum_programs.id"], ondelete="SET NULL"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(
        op.f("ix_internship_orders_organization_id"),
        "internship_orders",
        ["organization_id"],
        unique=False,
    )
    op.create_index(
        op.f("ix_internship_orders_owner_user_id"),
        "internship_orders",
        ["owner_user_id"],
        unique=False,
    )
    op.create_index(
        op.f("ix_internship_orders_employee_id"),
        "internship_orders",
        ["employee_id"],
        unique=False,
    )

    op.add_column("medical_campaigns", sa.Column("campaign_year", sa.Integer(), nullable=True))
    op.add_column(
        "medical_campaigns",
        sa.Column("campaign_kind", sa.String(length=64), server_default="periodic", nullable=False),
    )
    op.add_column(
        "medical_campaigns",
        sa.Column("workflow_status", sa.String(length=32), server_default="draft", nullable=False),
    )


def downgrade() -> None:
    op.drop_column("medical_campaigns", "workflow_status")
    op.drop_column("medical_campaigns", "campaign_kind")
    op.drop_column("medical_campaigns", "campaign_year")

    op.drop_index(op.f("ix_internship_orders_employee_id"), table_name="internship_orders")
    op.drop_index(op.f("ix_internship_orders_owner_user_id"), table_name="internship_orders")
    op.drop_index(op.f("ix_internship_orders_organization_id"), table_name="internship_orders")
    op.drop_table("internship_orders")

    op.drop_index(op.f("ix_timesheet_day_cells_cell_date"), table_name="timesheet_day_cells")
    op.drop_index(op.f("ix_timesheet_day_cells_employee_id"), table_name="timesheet_day_cells")
    op.drop_index(op.f("ix_timesheet_day_cells_organization_id"), table_name="timesheet_day_cells")
    op.drop_table("timesheet_day_cells")

    op.drop_column("timesheet_months", "month")
    op.drop_column("timesheet_months", "year")

    op.drop_column("curriculum_programs", "practice_percent")
    op.drop_column("curriculum_programs", "total_hours")
    op.drop_column("curriculum_programs", "workflow_status")
    op.drop_column("curriculum_programs", "program_type")