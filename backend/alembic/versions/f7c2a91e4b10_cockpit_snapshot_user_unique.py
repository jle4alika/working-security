"""cockpit_snapshots: один snapshot на пользователя

Revision ID: f7c2a91e4b10
Revises: 6cdd49df593a
Create Date: 2026-12-11
"""

from __future__ import annotations

from alembic import op

revision = "f7c2a91e4b10"
down_revision = "6cdd49df593a"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.drop_index(op.f("ix_cockpit_snapshots_user_id"), table_name="cockpit_snapshots")
    op.create_index(
        op.f("ix_cockpit_snapshots_user_id"),
        "cockpit_snapshots",
        ["user_id"],
        unique=True,
    )


def downgrade() -> None:
    op.drop_index(op.f("ix_cockpit_snapshots_user_id"), table_name="cockpit_snapshots")
    op.create_index(
        op.f("ix_cockpit_snapshots_user_id"),
        "cockpit_snapshots",
        ["user_id"],
        unique=False,
    )
