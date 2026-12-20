"""merge audit, document_templates, org fk cascades

Revision ID: a8fdabfbc8dd
Revises: b8c4e1a92f03, b8c4e1f92a10, c8f91e2a4b7d
Create Date: 2026-12-11 12:26:41.481402

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'a8fdabfbc8dd'
down_revision: Union[str, None] = ('b8c4e1a92f03', 'b8c4e1f92a10', 'c8f91e2a4b7d')
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    pass


def downgrade() -> None:
    pass
