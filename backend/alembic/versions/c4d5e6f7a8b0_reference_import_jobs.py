"""Таблица reference_import_jobs для admin-импорта приложений Б/Г.

Revision ID: c4d5e6f7a8b0
Revises: a1b2c3d4e5f9
Create Date: 2026-12-20 13:10:00.000000
"""

from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision: str = "c4d5e6f7a8b0"
down_revision: Union[str, None] = "a1b2c3d4e5f9"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "reference_import_jobs",
        sa.Column("actor_user_id", sa.UUID(), nullable=False),
        sa.Column("kind", sa.String(length=64), nullable=False),
        sa.Column("edition_id", sa.UUID(), nullable=True),
        sa.Column("status", sa.String(length=64), server_default="pending", nullable=False),
        sa.Column(
            "errors",
            postgresql.JSONB(astext_type=sa.Text()),
            server_default="[]",
            nullable=False,
        ),
        sa.Column(
            "stats",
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
        sa.Column(
            "id",
            sa.UUID(),
            server_default=sa.text("gen_random_uuid()"),
            nullable=False,
        ),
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
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(
        op.f("ix_reference_import_jobs_actor_user_id"),
        "reference_import_jobs",
        ["actor_user_id"],
        unique=False,
    )
    op.create_index(
        op.f("ix_reference_import_jobs_kind"),
        "reference_import_jobs",
        ["kind"],
        unique=False,
    )


def downgrade() -> None:
    op.drop_index(op.f("ix_reference_import_jobs_kind"), table_name="reference_import_jobs")
    op.drop_index(op.f("ix_reference_import_jobs_actor_user_id"), table_name="reference_import_jobs")
    op.drop_table("reference_import_jobs")
