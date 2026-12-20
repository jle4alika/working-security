"""Сквозной слой §8: employee_import_jobs

Revision ID: d1e2f3a4b5c6
Revises: b8d4e1f2a3c6
Create Date: 2026-12-11 18:00:00.000000

"""

from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision: str = "d1e2f3a4b5c6"
down_revision: Union[str, None] = "b8d4e1f2a3c6"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "employee_import_jobs",
        sa.Column("organization_id", sa.UUID(), nullable=False),
        sa.Column("owner_user_id", sa.UUID(), nullable=False),
        sa.Column("title", sa.String(length=512), nullable=False),
        sa.Column("status", sa.String(length=64), server_default="pending", nullable=False),
        sa.Column("source_type", sa.String(length=32), server_default="1c_zup", nullable=False),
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
        op.f("ix_employee_import_jobs_organization_id"),
        "employee_import_jobs",
        ["organization_id"],
        unique=False,
    )
    op.create_index(
        op.f("ix_employee_import_jobs_owner_user_id"),
        "employee_import_jobs",
        ["owner_user_id"],
        unique=False,
    )


def downgrade() -> None:
    op.drop_index(op.f("ix_employee_import_jobs_owner_user_id"), table_name="employee_import_jobs")
    op.drop_index(
        op.f("ix_employee_import_jobs_organization_id"), table_name="employee_import_jobs"
    )
    op.drop_table("employee_import_jobs")