"""SQL: pgvector, память агента и шаблоны промптов."""

from __future__ import annotations

from typing import Any
from uuid import UUID

from sqlalchemy import select, text, update
from sqlalchemy.ext.asyncio import AsyncSession

from domain.chatbot.ports import (
    AbstractKnowledgeSearch,
    AbstractMemoryStore,
    AbstractPromptStore,
    KnowledgeHit,
    PromptTemplate,
)
from domains.ot.infrastructure.models import (
    AgentMemoryModel,
    AgentPromptTemplateModel,
    KnowledgeChunkModel,
)
from infrastructure.rag.prompt_files import load_prompt_yaml


class SqlAlchemyKnowledgeSearch(AbstractKnowledgeSearch):
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def search(self, embedding: list[float], *, top_k: int) -> list[KnowledgeHit]:
        if not embedding or top_k <= 0:
            return []
        vector_literal = "[" + ",".join(f"{value:.8f}" for value in embedding) + "]"
        try:
            result = await self._session.execute(
                text("""
                    SELECT content, metadata, 1 - (embedding <=> CAST(:embedding AS vector)) AS score
                    FROM knowledge_chunks
                    WHERE embedding IS NOT NULL
                    ORDER BY embedding <=> CAST(:embedding AS vector)
                    LIMIT :top_k
                    """),
                {"embedding": vector_literal, "top_k": top_k},
            )
            rows = result.mappings().all()
        except Exception:
            return []
        hits: list[KnowledgeHit] = []
        for row in rows:
            content = str(row.get("content") or "").strip()
            if not content:
                continue
            metadata = row.get("metadata") or {}
            if not isinstance(metadata, dict):
                metadata = {}
            hits.append(
                KnowledgeHit(
                    content=content,
                    score=float(row.get("score") or 0.0),
                    metadata=metadata,
                )
            )
        return hits

    async def upsert_chunk(
        self,
        *,
        source: str,
        source_id: str,
        chunk_index: int,
        content: str,
        metadata: dict[str, Any],
        embedding: list[float],
    ) -> None:
        existing = await self._session.execute(
            select(KnowledgeChunkModel).where(
                KnowledgeChunkModel.source == source,
                KnowledgeChunkModel.source_id == source_id,
                KnowledgeChunkModel.chunk_index == chunk_index,
            )
        )
        row = existing.scalar_one_or_none()
        if row is None:
            row = KnowledgeChunkModel(
                source=source,
                source_id=source_id,
                chunk_index=chunk_index,
                content=content,
                extra_metadata=metadata,
                embedding=embedding,
            )
            self._session.add(row)
            return
        row.content = content
        row.extra_metadata = metadata
        row.embedding = embedding


class SqlAlchemyPromptStore(AbstractPromptStore):
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def get_active(self, code: str) -> PromptTemplate | None:
        try:
            result = await self._session.execute(
                select(AgentPromptTemplateModel)
                .where(
                    AgentPromptTemplateModel.code == code,
                    AgentPromptTemplateModel.is_active.is_(True),
                )
                .order_by(AgentPromptTemplateModel.created_at.desc())
            )
            row = result.scalars().first()
        except Exception:
            row = None
        file_prompt = load_prompt_yaml(code)
        if row is not None and (file_prompt is None or row.version == file_prompt.version):
            return PromptTemplate(
                code=row.code, system_prompt=row.system_prompt, version=row.version
            )
        if file_prompt is None:
            return None
        try:
            await self._session.execute(
                update(AgentPromptTemplateModel)
                .where(
                    AgentPromptTemplateModel.code == code,
                    AgentPromptTemplateModel.is_active.is_(True),
                )
                .values(is_active=False)
            )
            self._session.add(
                AgentPromptTemplateModel(
                    code=file_prompt.code,
                    system_prompt=file_prompt.system_prompt,
                    version=file_prompt.version,
                    is_active=True,
                )
            )
            await self._session.flush()
        except Exception:
            pass
        return file_prompt


class SqlAlchemyMemoryStore(AbstractMemoryStore):
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def recent_notes(
        self,
        *,
        organization_id: UUID | None,
        user_key: str,
        session_key: str,
        limit: int = 4,
    ) -> list[str]:
        try:
            query = (
                select(AgentMemoryModel)
                .where(AgentMemoryModel.session_key == session_key)
                .order_by(AgentMemoryModel.created_at.desc())
                .limit(limit)
            )
            if organization_id is not None:
                query = query.where(AgentMemoryModel.organization_id == organization_id)
            if user_key:
                query = query.where(AgentMemoryModel.user_key == user_key)
            result = await self._session.execute(query)
            rows = list(result.scalars().all())
        except Exception:
            return []
        notes = [row.content.strip() for row in reversed(rows) if row.content.strip()]
        return notes

    async def remember(
        self,
        *,
        organization_id: UUID | None,
        user_key: str,
        session_key: str,
        content: str,
        metadata: dict[str, Any] | None = None,
    ) -> None:
        text_value = content.strip()
        if not text_value:
            return
        try:
            self._session.add(
                AgentMemoryModel(
                    organization_id=organization_id,
                    user_key=user_key[:128],
                    session_key=session_key[:128],
                    scope="session",
                    content=text_value[:2000],
                    extra_metadata=metadata or {},
                )
            )
            await self._session.flush()
        except Exception:
            return
