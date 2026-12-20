"""Серверные default для UUID PK и timestamps на таблицах без gen_random_uuid.

Revision ID: a1b2c3d4e5f9
Revises: f3b4c5d6e7f8
Create Date: 2026-12-20 12:40:00.000000
"""

from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op

revision: str = "a1b2c3d4e5f9"
down_revision: Union[str, None] = "f3b4c5d6e7f8"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

# Таблицы, созданные без server_default в поздних ревизиях.
_TABLES = (
    "course_dialog_states",
    "employee_import_jobs",
    "exam_attempts",
    "incident_attachments",
    "incident_stages",
    "internship_orders",
    "legal_document_versions",
    "ot_annual_plans",
    "ot_budget_lines",
    "prescription_violations",
    "sfr_activities",
    "sfr_expense_transfers",
    "sout_import_jobs",
    "special_tariff_applications",
    "timesheet_day_cells",
    "work_permit_participants",
)

_UUID_DEFAULT = "gen_random_uuid()"
_TS_DEFAULT = "TIMEZONE('utc', now())"


def upgrade() -> None:
    for table_name in _TABLES:
        op.execute(
            sa.text(f'ALTER TABLE "{table_name}" ALTER COLUMN id SET DEFAULT {_UUID_DEFAULT}')
        )
        op.execute(
            sa.text(f'ALTER TABLE "{table_name}" ALTER COLUMN created_at SET DEFAULT {_TS_DEFAULT}')
        )
        op.execute(
            sa.text(f'ALTER TABLE "{table_name}" ALTER COLUMN updated_at SET DEFAULT {_TS_DEFAULT}')
        )


def downgrade() -> None:
    for table_name in _TABLES:
        op.execute(sa.text(f'ALTER TABLE "{table_name}" ALTER COLUMN id DROP DEFAULT'))
        op.execute(sa.text(f'ALTER TABLE "{table_name}" ALTER COLUMN created_at DROP DEFAULT'))
        op.execute(sa.text(f'ALTER TABLE "{table_name}" ALTER COLUMN updated_at DROP DEFAULT'))
