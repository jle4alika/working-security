"""audit_item_results

Revision ID: b8c4e1a92f03
Revises: 75d970ff23dc
Create Date: 2026-12-11 12:30:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

revision: str = "b8c4e1a92f03"
down_revision: Union[str, None] = "75d970ff23dc"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column("audit_inspections", sa.Column("client_id", sa.String(length=64), nullable=True))
    op.create_index(
        op.f("ix_audit_inspections_client_id"),
        "audit_inspections",
        ["client_id"],
        unique=False,
    )
    op.create_unique_constraint(
        "uq_audit_inspections_org_client",
        "audit_inspections",
        ["organization_id", "client_id"],
    )

    op.create_table(
        "audit_item_results",
        sa.Column("inspection_id", sa.UUID(), nullable=False),
        sa.Column("checklist_item_id", sa.UUID(), nullable=True),
        sa.Column("client_id", sa.String(length=64), nullable=True),
        sa.Column("answer", sa.String(length=64), nullable=False),
        sa.Column("legal_basis", sa.Text(), nullable=False),
        sa.Column("penalties", postgresql.JSONB(astext_type=sa.Text()), nullable=False),
        sa.Column("photo_file_ids", postgresql.JSONB(astext_type=sa.Text()), nullable=False),
        sa.Column("id", sa.Uuid(), server_default=sa.text("gen_random_uuid()"), nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(),
            server_default=sa.text("TIMEZONE('utc', now())"),
            nullable=False,
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(),
            server_default=sa.text("TIMEZONE('utc', now())"),
            nullable=False,
        ),
        sa.ForeignKeyConstraint(
            ["checklist_item_id"],
            ["audit_checklist_items.id"],
            ondelete="SET NULL",
        ),
        sa.ForeignKeyConstraint(
            ["inspection_id"],
            ["audit_inspections.id"],
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint(
            "inspection_id",
            "client_id",
            name="uq_audit_item_results_inspection_client",
        ),
    )
    op.create_index(
        op.f("ix_audit_item_results_checklist_item_id"),
        "audit_item_results",
        ["checklist_item_id"],
        unique=False,
    )
    op.create_index(
        op.f("ix_audit_item_results_inspection_id"),
        "audit_item_results",
        ["inspection_id"],
        unique=False,
    )

    op.create_table(
        "violation_remediation_plans",
        sa.Column("inspection_id", sa.UUID(), nullable=False),
        sa.Column("status", sa.String(length=64), nullable=False),
        sa.Column("payload", postgresql.JSONB(astext_type=sa.Text()), nullable=False),
        sa.Column("id", sa.Uuid(), server_default=sa.text("gen_random_uuid()"), nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(),
            server_default=sa.text("TIMEZONE('utc', now())"),
            nullable=False,
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(),
            server_default=sa.text("TIMEZONE('utc', now())"),
            nullable=False,
        ),
        sa.ForeignKeyConstraint(
            ["inspection_id"],
            ["audit_inspections.id"],
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(
        op.f("ix_violation_remediation_plans_inspection_id"),
        "violation_remediation_plans",
        ["inspection_id"],
        unique=True,
    )


def downgrade() -> None:
    op.drop_index(
        op.f("ix_violation_remediation_plans_inspection_id"),
        table_name="violation_remediation_plans",
    )
    op.drop_table("violation_remediation_plans")
    op.drop_index(op.f("ix_audit_item_results_inspection_id"), table_name="audit_item_results")
    op.drop_index(
        op.f("ix_audit_item_results_checklist_item_id"),
        table_name="audit_item_results",
    )
    op.drop_table("audit_item_results")
    op.drop_constraint("uq_audit_inspections_org_client", "audit_inspections", type_="unique")
    op.drop_index(op.f("ix_audit_inspections_client_id"), table_name="audit_inspections")
    op.drop_column("audit_inspections", "client_id")