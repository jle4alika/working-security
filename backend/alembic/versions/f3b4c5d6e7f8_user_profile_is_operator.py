"""user_profiles.is_operator для роли оператора админки

Revision ID: f3b4c5d6e7f8
Revises: f1a2b3c4d5e6
Create Date: 2026-12-11 21:00:00.000000

"""

from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op

revision: str = "f3b4c5d6e7f8"
down_revision: Union[str, None] = "f1a2b3c4d5e6"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column(
        "user_profiles",
        sa.Column("is_operator", sa.Boolean(), server_default=sa.text("false"), nullable=False),
    )
    op.alter_column("user_profiles", "is_operator", server_default=None)


def downgrade() -> None:
    op.drop_column("user_profiles", "is_operator")