"""document_templates, module_deliverables, reference_editions constraints

Revision ID: b8c4e1f92a10
Revises: 75d970ff23dc
Create Date: 2025-12-11 12:30:00.000000

"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

revision: str = "b8c4e1f92a10"
down_revision: Union[str, None] = "75d970ff23dc"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column("reference_editions", sa.Column("source_uri", sa.String(length=512), nullable=True))
    op.create_unique_constraint(
        "uq_reference_editions_code_version", "reference_editions", ["code", "version"]
    )

    op.create_table(
        "document_templates",
        sa.Column("module_code", sa.String(length=8), nullable=False),
        sa.Column("template_code", sa.String(length=128), nullable=False),
        sa.Column("edition_id", sa.UUID(), nullable=True),
        sa.Column("storage_key", sa.String(length=512), nullable=False, server_default=""),
        sa.Column("title", sa.String(length=255), nullable=False, server_default=""),
        sa.Column("id", sa.Uuid(), server_default=sa.text("gen_random_uuid()"), nullable=False),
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
        sa.UniqueConstraint(
            "module_code",
            "template_code",
            "edition_id",
            name="uq_document_templates_module_template_edition",
        ),
    )
    op.create_index(
        op.f("ix_document_templates_module_code"), "document_templates", ["module_code"], unique=False
    )

    op.create_table(
        "module_deliverables",
        sa.Column("module_code", sa.String(length=8), nullable=False),
        sa.Column("code", sa.String(length=64), nullable=False),
        sa.Column("title", sa.String(length=255), nullable=False, server_default=""),
        sa.Column("template_code", sa.String(length=128), nullable=True),
        sa.Column("id", sa.Uuid(), server_default=sa.text("gen_random_uuid()"), nullable=False),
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
        sa.UniqueConstraint("module_code", "code", name="uq_module_deliverables_module_code"),
    )
    op.create_index(
        op.f("ix_module_deliverables_module_code"),
        "module_deliverables",
        ["module_code"],
        unique=False,
    )


def downgrade() -> None:
    op.drop_index(op.f("ix_module_deliverables_module_code"), table_name="module_deliverables")
    op.drop_table("module_deliverables")
    op.drop_index(op.f("ix_document_templates_module_code"), table_name="document_templates")
    op.drop_table("document_templates")
    op.drop_constraint("uq_reference_editions_code_version", "reference_editions", type_="unique")
    op.drop_column("reference_editions", "source_uri")