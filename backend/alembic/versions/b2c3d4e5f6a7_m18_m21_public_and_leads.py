"""M18-M21 public tables, leads extension, registration legal docs.

Revision ID: b2c3d4e5f6a7
Revises: c3d4e5f6a7b8
Create Date: 2026-12-11 16:00:00.000000
"""

from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision: str = "b2c3d4e5f6a7"
down_revision: Union[str, None] = "c3d4e5f6a7b8"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column(
        "connection_requests",
        sa.Column("lead_kind", sa.String(length=32), server_default="connection", nullable=False),
    )
    op.create_table(
        "special_tariff_applications",
        sa.Column("contact_email", sa.String(length=255), nullable=False),
        sa.Column("contact_phone", sa.String(length=64), server_default="", nullable=False),
        sa.Column("basis_type", sa.String(length=64), server_default="", nullable=False),
        sa.Column("basis_reference", sa.String(length=255), server_default="", nullable=False),
        sa.Column("status", sa.String(length=32), server_default="new", nullable=False),
        sa.Column(
            "payload",
            postgresql.JSONB(astext_type=sa.Text()),
            server_default=sa.text("'{}'::jsonb"),
            nullable=False,
        ),
        sa.Column("id", sa.UUID(), nullable=False),
        sa.Column("created_at", sa.DateTime(), nullable=False),
        sa.Column("updated_at", sa.DateTime(), nullable=False),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_table(
        "legal_document_versions",
        sa.Column("slug", sa.String(length=64), nullable=False),
        sa.Column("version", sa.String(length=32), nullable=False),
        sa.Column("url", sa.String(length=512), nullable=False),
        sa.Column("id", sa.UUID(), nullable=False),
        sa.Column("created_at", sa.DateTime(), nullable=False),
        sa.Column("updated_at", sa.DateTime(), nullable=False),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(
        op.f("ix_legal_document_versions_slug"),
        "legal_document_versions",
        ["slug"],
        unique=False,
    )
    op.create_table(
        "exam_attempts",
        sa.Column("exam_session_id", sa.UUID(), nullable=False),
        sa.Column("organization_id", sa.UUID(), nullable=False),
        sa.Column("learner_name", sa.String(length=255), nullable=False),
        sa.Column("status", sa.String(length=32), server_default="in_progress", nullable=False),
        sa.Column(
            "payload",
            postgresql.JSONB(astext_type=sa.Text()),
            server_default=sa.text("'{}'::jsonb"),
            nullable=False,
        ),
        sa.Column("id", sa.UUID(), nullable=False),
        sa.Column("created_at", sa.DateTime(), nullable=False),
        sa.Column("updated_at", sa.DateTime(), nullable=False),
        sa.ForeignKeyConstraint(["exam_session_id"], ["exam_sessions.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(
        op.f("ix_exam_attempts_exam_session_id"), "exam_attempts", ["exam_session_id"], unique=False
    )
    op.create_index(
        op.f("ix_exam_attempts_organization_id"), "exam_attempts", ["organization_id"], unique=False
    )
    op.create_table(
        "course_dialog_states",
        sa.Column("course_id", sa.UUID(), nullable=False),
        sa.Column("organization_id", sa.UUID(), nullable=False),
        sa.Column("share_token", sa.String(length=64), nullable=False),
        sa.Column("learner_name", sa.String(length=255), server_default="", nullable=False),
        sa.Column("step_index", sa.Integer(), server_default="0", nullable=False),
        sa.Column(
            "payload",
            postgresql.JSONB(astext_type=sa.Text()),
            server_default=sa.text("'{}'::jsonb"),
            nullable=False,
        ),
        sa.Column("id", sa.UUID(), nullable=False),
        sa.Column("created_at", sa.DateTime(), nullable=False),
        sa.Column("updated_at", sa.DateTime(), nullable=False),
        sa.ForeignKeyConstraint(["course_id"], ["chatbot_courses.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(
        op.f("ix_course_dialog_states_course_id"),
        "course_dialog_states",
        ["course_id"],
        unique=False,
    )
    op.create_index(
        op.f("ix_course_dialog_states_organization_id"),
        "course_dialog_states",
        ["organization_id"],
        unique=False,
    )
    op.create_index(
        op.f("ix_course_dialog_states_share_token"),
        "course_dialog_states",
        ["share_token"],
        unique=False,
    )


def downgrade() -> None:
    op.drop_index(op.f("ix_course_dialog_states_share_token"), table_name="course_dialog_states")
    op.drop_index(
        op.f("ix_course_dialog_states_organization_id"), table_name="course_dialog_states"
    )
    op.drop_index(op.f("ix_course_dialog_states_course_id"), table_name="course_dialog_states")
    op.drop_table("course_dialog_states")
    op.drop_index(op.f("ix_exam_attempts_organization_id"), table_name="exam_attempts")
    op.drop_index(op.f("ix_exam_attempts_exam_session_id"), table_name="exam_attempts")
    op.drop_table("exam_attempts")
    op.drop_index(op.f("ix_legal_document_versions_slug"), table_name="legal_document_versions")
    op.drop_table("legal_document_versions")
    op.drop_table("special_tariff_applications")
    op.drop_column("connection_requests", "lead_kind")