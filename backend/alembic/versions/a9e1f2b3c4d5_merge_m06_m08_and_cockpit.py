"""merge M06-M08 deepen and cockpit snapshot unique

Revision ID: a9e1f2b3c4d5
Revises: f7a8b9c0d1e2, f7c2a91e4b10
Create Date: 2026-12-11 14:30:00.000000

"""

from typing import Sequence, Union

from alembic import op

revision: str = "a9e1f2b3c4d5"
down_revision: Union[str, tuple[str, ...], None] = ("f7a8b9c0d1e2", "f7c2a91e4b10")
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    pass


def downgrade() -> None:
    pass