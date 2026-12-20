"""FK organizations.owner_user_id и organization_id модульных таблиц.

Revision ID: c8f91e2a4b7d
Revises: 75d970ff23dc
Create Date: 2026-12-11

Политика ON DELETE:
- organizations.owner_user_id -> users.id: RESTRICT (нельзя удалить владельца с организациями).
- *_organization_id -> organizations.id: CASCADE (данные модулей живут в контексте org).
- files.organization_id (nullable): SET NULL при удалении org.
"""

from __future__ import annotations

from typing import Sequence, Union

from alembic import op


revision: str = "c8f91e2a4b7d"
down_revision: Union[str, None] = "75d970ff23dc"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

_MODULE_ORG_TABLES = (
    "audit_inspections",
    "chatbot_courses",
    "curriculum_programs",
    "departments",
    "document_pack_runs",
    "employees",
    "equipment_units",
    "exam_sessions",
    "incident_cases",
    "instruction_projects",
    "medical_campaigns",
    "ot_plan_items",
    "plant_sites",
    "ppe_issues",
    "prescription_rounds",
    "risk_cards",
    "sfr_year_cases",
    "sout_workplaces",
    "timesheet_months",
    "training_sessions",
    "vaccination_events",
    "work_permits",
)


def upgrade() -> None:
    op.create_foreign_key(
        "fk_organizations_owner_user_id_users",
        "organizations",
        "users",
        ["owner_user_id"],
        ["id"],
        ondelete="RESTRICT",
    )
    op.create_foreign_key(
        "fk_user_active_organizations_organization_id",
        "user_active_organizations",
        "organizations",
        ["organization_id"],
        ["id"],
        ondelete="CASCADE",
    )
    for table in _MODULE_ORG_TABLES:
        op.create_foreign_key(
            f"fk_{table}_organization_id_organizations",
            table,
            "organizations",
            ["organization_id"],
            ["id"],
            ondelete="CASCADE",
        )
    op.create_foreign_key(
        "fk_files_organization_id_organizations",
        "files",
        "organizations",
        ["organization_id"],
        ["id"],
        ondelete="SET NULL",
    )


def downgrade() -> None:
    op.drop_constraint("fk_files_organization_id_organizations", "files", type_="foreignkey")
    for table in reversed(_MODULE_ORG_TABLES):
        op.drop_constraint(f"fk_{table}_organization_id_organizations", table, type_="foreignkey")
    op.drop_constraint(
        "fk_user_active_organizations_organization_id",
        "user_active_organizations",
        type_="foreignkey",
    )
    op.drop_constraint("fk_organizations_owner_user_id_users", "organizations", type_="foreignkey")