"""merge_privacy_and_m02_m05

Revision ID: 6cdd49df593a
Revises: d4e2f8a1b3c0, e1b2c3d4e5f6
Create Date: 2026-12-11 13:06:18.254632

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '6cdd49df593a'
down_revision: Union[str, None] = ('d4e2f8a1b3c0', 'e1b2c3d4e5f6')
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    pass


def downgrade() -> None:
    pass
