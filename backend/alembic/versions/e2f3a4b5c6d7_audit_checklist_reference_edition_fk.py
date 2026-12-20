"""audit_checklist_items FK на reference_editions

Revision ID: e2f3a4b5c6d7
Revises: d1e2f3a4b5c6
Create Date: 2026-12-11 20:00:00.000000

"""

from typing import Sequence, Union

from alembic import op

revision: str = "e2f3a4b5c6d7"
down_revision: Union[str, None] = "d1e2f3a4b5c6"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.execute(
        """
        UPDATE audit_checklist_items AS c
        SET edition_id = NULL
        WHERE edition_id IS NOT NULL
          AND NOT EXISTS (
              SELECT 1 FROM reference_editions r WHERE r.id = c.edition_id
          )
        """
    )
    op.create_index(
        op.f("ix_audit_checklist_items_edition_id"),
        "audit_checklist_items",
        ["edition_id"],
        unique=False,
    )
    op.create_index(
        op.f("ix_audit_checklist_items_industry_block"),
        "audit_checklist_items",
        ["industry_block"],
        unique=False,
    )
    op.create_foreign_key(
        "fk_audit_checklist_items_edition_id_reference_editions",
        "audit_checklist_items",
        "reference_editions",
        ["edition_id"],
        ["id"],
        ondelete="SET NULL",
    )


def downgrade() -> None:
    op.drop_constraint(
        "fk_audit_checklist_items_edition_id_reference_editions",
        "audit_checklist_items",
        type_="foreignkey",
    )
    op.drop_index(op.f("ix_audit_checklist_items_industry_block"), table_name="audit_checklist_items")
    op.drop_index(op.f("ix_audit_checklist_items_edition_id"), table_name="audit_checklist_items")