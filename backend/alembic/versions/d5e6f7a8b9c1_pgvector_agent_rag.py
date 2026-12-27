"""pgvector: база знаний, память агента и шаблоны промптов М20.

Revision ID: d5e6f7a8b9c1
Revises: c4d5e6f7a8b0
Create Date: 2026-12-21 12:00:00.000000
"""

from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision: str = "d5e6f7a8b9c1"
down_revision: Union[str, None] = "c4d5e6f7a8b0"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

_EMBEDDING_DIM = 1536


def upgrade() -> None:
    op.execute(sa.text("CREATE EXTENSION IF NOT EXISTS vector"))
    op.create_table(
        "knowledge_chunks",
        sa.Column("source", sa.String(length=128), nullable=False),
        sa.Column("source_id", sa.String(length=255), nullable=False),
        sa.Column("chunk_index", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("content", sa.Text(), nullable=False),
        sa.Column(
            "metadata",
            postgresql.JSONB(astext_type=sa.Text()),
            server_default="{}",
            nullable=False,
        ),
        sa.Column("embedding", postgresql.ARRAY(sa.Float()), nullable=True),
        sa.Column(
            "id",
            sa.UUID(),
            server_default=sa.text("gen_random_uuid()"),
            nullable=False,
        ),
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
            "source", "source_id", "chunk_index", name="uq_knowledge_chunks_source_chunk"
        ),
    )
    op.execute(
        sa.text(
            f"ALTER TABLE knowledge_chunks ALTER COLUMN embedding TYPE vector({_EMBEDDING_DIM}) "
            "USING embedding::vector"
        )
    )
    op.create_index("ix_knowledge_chunks_source", "knowledge_chunks", ["source"])
    op.execute(
        sa.text(
            "CREATE INDEX IF NOT EXISTS ix_knowledge_chunks_embedding_hnsw "
            "ON knowledge_chunks USING hnsw (embedding vector_cosine_ops)"
        )
    )

    op.create_table(
        "agent_memory",
        sa.Column("organization_id", sa.UUID(), nullable=True),
        sa.Column("user_key", sa.String(length=128), nullable=False, server_default=""),
        sa.Column("session_key", sa.String(length=128), nullable=False, server_default=""),
        sa.Column("scope", sa.String(length=32), nullable=False, server_default="session"),
        sa.Column("content", sa.Text(), nullable=False),
        sa.Column(
            "metadata",
            postgresql.JSONB(astext_type=sa.Text()),
            server_default="{}",
            nullable=False,
        ),
        sa.Column(
            "id",
            sa.UUID(),
            server_default=sa.text("gen_random_uuid()"),
            nullable=False,
        ),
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
    )
    op.create_index("ix_agent_memory_organization_id", "agent_memory", ["organization_id"])
    op.create_index("ix_agent_memory_session_key", "agent_memory", ["session_key"])
    op.create_index(
        "ix_agent_memory_scope_session",
        "agent_memory",
        ["scope", "session_key"],
    )

    op.create_table(
        "agent_prompt_templates",
        sa.Column("code", sa.String(length=64), nullable=False),
        sa.Column("system_prompt", sa.Text(), nullable=False),
        sa.Column("version", sa.String(length=32), nullable=False, server_default="1"),
        sa.Column("is_active", sa.Boolean(), nullable=False, server_default=sa.text("true")),
        sa.Column(
            "id",
            sa.UUID(),
            server_default=sa.text("gen_random_uuid()"),
            nullable=False,
        ),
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
        sa.UniqueConstraint("code", "version", name="uq_agent_prompt_templates_code_version"),
    )
    op.create_index("ix_agent_prompt_templates_code", "agent_prompt_templates", ["code"])


def downgrade() -> None:
    op.drop_index("ix_agent_prompt_templates_code", table_name="agent_prompt_templates")
    op.drop_table("agent_prompt_templates")
    op.drop_index("ix_agent_memory_scope_session", table_name="agent_memory")
    op.drop_index("ix_agent_memory_session_key", table_name="agent_memory")
    op.drop_index("ix_agent_memory_organization_id", table_name="agent_memory")
    op.drop_table("agent_memory")
    op.execute(sa.text("DROP INDEX IF EXISTS ix_knowledge_chunks_embedding_hnsw"))
    op.drop_index("ix_knowledge_chunks_source", table_name="knowledge_chunks")
    op.drop_table("knowledge_chunks")
