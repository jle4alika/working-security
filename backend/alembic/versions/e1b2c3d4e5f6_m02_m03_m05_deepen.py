"""M02 violations, M03 workflow, round audit link

Revision ID: e1b2c3d4e5f6
Revises: a8fdabfbc8dd
Create Date: 2026-12-11 13:10:00.000000

"""

from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision: str = "e1b2c3d4e5f6"
down_revision: Union[str, None] = "a8fdabfbc8dd"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column(
        "prescription_rounds",
        sa.Column("stage", sa.String(length=16), server_default="I", nullable=False),
    )
    op.add_column(
        "prescription_rounds",
        sa.Column("audit_inspection_id", sa.UUID(), nullable=True),
    )
    op.create_index(
        op.f("ix_prescription_rounds_audit_inspection_id"),
        "prescription_rounds",
        ["audit_inspection_id"],
        unique=False,
    )
    op.create_foreign_key(
        "fk_prescription_rounds_audit_inspection_id",
        "prescription_rounds",
        "audit_inspections",
        ["audit_inspection_id"],
        ["id"],
        ondelete="SET NULL",
    )

    op.create_table(
        "prescription_violations",
        sa.Column("round_id", sa.UUID(), nullable=False),
        sa.Column("checklist_item_id", sa.UUID(), nullable=True),
        sa.Column("responsible_employee_id", sa.UUID(), nullable=True),
        sa.Column("department_name", sa.String(length=255), server_default="", nullable=False),
        sa.Column("measure", sa.Text(), server_default="", nullable=False),
        sa.Column("due_date", sa.Date(), nullable=True),
        sa.Column("remediated_at", sa.DateTime(), nullable=True),
        sa.Column("id", sa.UUID(), nullable=False),
        sa.Column("created_at", sa.DateTime(), nullable=False),
        sa.Column("updated_at", sa.DateTime(), nullable=False),
        sa.ForeignKeyConstraint(["checklist_item_id"], ["audit_checklist_items.id"], ondelete="SET NULL"),
        sa.ForeignKeyConstraint(["responsible_employee_id"], ["employees.id"], ondelete="SET NULL"),
        sa.ForeignKeyConstraint(["round_id"], ["prescription_rounds.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(
        op.f("ix_prescription_violations_round_id"),
        "prescription_violations",
        ["round_id"],
        unique=False,
    )
    op.create_index(
        op.f("ix_prescription_violations_checklist_item_id"),
        "prescription_violations",
        ["checklist_item_id"],
        unique=False,
    )
    op.create_index(
        op.f("ix_prescription_violations_responsible_employee_id"),
        "prescription_violations",
        ["responsible_employee_id"],
        unique=False,
    )

    op.add_column(
        "instruction_projects",
        sa.Column("workflow_status", sa.String(length=32), server_default="draft", nullable=False),
    )
    op.add_column(
        "instruction_projects",
        sa.Column("published_at", sa.DateTime(), nullable=True),
    )
    op.add_column(
        "instruction_projects",
        sa.Column("review_due_date", sa.Date(), nullable=True),
    )


def downgrade() -> None:
    op.drop_column("instruction_projects", "review_due_date")
    op.drop_column("instruction_projects", "published_at")
    op.drop_column("instruction_projects", "workflow_status")

    op.drop_index(
        op.f("ix_prescription_violations_responsible_employee_id"),
        table_name="prescription_violations",
    )
    op.drop_index(
        op.f("ix_prescription_violations_checklist_item_id"),
        table_name="prescription_violations",
    )
    op.drop_index(op.f("ix_prescription_violations_round_id"), table_name="prescription_violations")
    op.drop_table("prescription_violations")

    op.drop_constraint(
        "fk_prescription_rounds_audit_inspection_id",
        "prescription_rounds",
        type_="foreignkey",
    )
    op.drop_index(
        op.f("ix_prescription_rounds_audit_inspection_id"),
        table_name="prescription_rounds",
    )
    op.drop_column("prescription_rounds", "audit_inspection_id")
    op.drop_column("prescription_rounds", "stage")