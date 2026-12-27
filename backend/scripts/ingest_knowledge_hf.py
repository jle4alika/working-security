"""Офлайн-загрузка небольших HF-выборки в knowledge_chunks.

Не вызывать на каждый HTTP-запрос. Полный ingest требует OPENAI_API_KEY и Postgres
с pgvector. Проверка выборки без ключа и без записи в БД:

  cd backend
  poetry run python scripts/ingest_knowledge_hf.py --dry-run --max-rows 2
  poetry run python scripts/ingest_knowledge_hf.py
"""

from __future__ import annotations

import argparse
import asyncio
import sys
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "api"))
sys.path.insert(0, str(ROOT))

from core.config import settings  # noqa: E402
from domain.chatbot.chunking import chunk_text  # noqa: E402
from domain.chatbot.relevance import (  # noqa: E402
    clip_text,
    dedup_chunks,
    is_noisy_law_heading,
    is_relevant,
    is_repealed,
    keep_chunk,
)
from infrastructure.rag.hf_rows import HfDatasetsError, filter_rows  # noqa: E402

_WIKI_TITLE_FILTERS = (
    "\"title\" LIKE '%Охрана труда%'",
    "\"title\" LIKE '%Трудовой кодекс%'",
    "\"title\" LIKE '%Пожарная безопасность%'",
    "\"title\" LIKE '%Средства индивидуальной защиты%'",
    "\"title\" LIKE '%Специальная оценка условий труда%'",
    "\"title\" LIKE '%Производственная травма%'",
    "\"title\" LIKE '%Инструктаж%'",
)

_LAW_FILTERS = (
    "\"headingIPS\" = 'Трудовой кодекс Российской Федерации'",
    "\"headingIPS\" LIKE '%охране труда%'",
    "\"headingIPS\" LIKE '%охрана труда%'",
    "\"headingIPS\" LIKE '%Трудовой кодекс Российской Федерации%'",
    "\"headingIPS\" LIKE '%специальной оценке условий труда%'",
    "\"headingIPS\" LIKE '%средств индивидуальной защиты%'",
    "\"headingIPS\" LIKE '%промышленной безопасности%'",
    "\"headingIPS\" LIKE '%несчастных случаях на производстве%'",
)


def _api_key() -> str:
    return (settings.OPENAI_API_KEY or settings.LLM_API_KEY).strip()


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Ingest HF knowledge for M20 RAG")
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Скачать маленькую выборку, отфильтровать и посчитать чанки без embeddings и БД",
    )
    parser.add_argument(
        "--max-rows",
        type=int,
        default=0,
        help="Лимит документов на датасет. 0 — взять INGEST_MAX_ROWS",
    )
    return parser.parse_args()


def _collect_filtered(
    dataset: str,
    config: str,
    split: str,
    filters: tuple[str, ...],
    *,
    limit: int,
) -> list[dict[str, Any]]:
    collected: list[dict[str, Any]] = []
    seen: set[str] = set()
    per_filter = max(limit, 1)
    for where in filters:
        if len(collected) >= limit:
            break
        try:
            batch = filter_rows(
                dataset,
                config,
                split,
                where=where,
                limit=min(per_filter, limit - len(collected) + 2),
            )
        except HfDatasetsError as exc:
            print(f"Пропуск фильтра {dataset}: {where}: {exc}")
            continue
        for row in batch:
            marker = str(
                row.get("pravogovruNd")
                or row.get("id")
                or row.get("title")
                or row.get("headingIPS")
                or ""
            )
            if not marker or marker in seen:
                continue
            seen.add(marker)
            collected.append(row)
            if len(collected) >= limit:
                break
    return collected[:limit]


def _wiki_docs(limit: int) -> list[dict[str, str]]:
    docs: list[dict[str, str]] = []
    rows = _collect_filtered(
        "wikimedia/wikipedia",
        "20231101.ru",
        "train",
        _WIKI_TITLE_FILTERS,
        limit=max(limit * 2, limit),
    )
    for row in rows:
        title = str(row.get("title") or "").strip()
        text = clip_text(str(row.get("text") or ""))
        if not is_relevant(title, text[:2000]):
            continue
        url = str(row.get("url") or f"https://ru.wikipedia.org/wiki/{title.replace(' ', '_')}")
        docs.append(
            {
                "source": "hf:wikipedia-ru",
                "source_id": str(row.get("id") or title),
                "title": title or "wikipedia",
                "text": f"{title}\n{text}",
                "url": url,
                "source_uri": url,
                "dataset_id": "wikimedia/wikipedia",
                "license": "cc-by-sa-3.0",
            }
        )
        if len(docs) >= limit:
            break
    return docs


def _law_docs(limit: int) -> list[dict[str, str]]:
    docs: list[dict[str, str]] = []
    rows = _collect_filtered(
        "irlspbru/RusLawOD",
        "default",
        "train",
        _LAW_FILTERS,
        limit=max(limit * 3, limit),
    )
    for row in rows:
        status = str(row.get("statusIPS") or "")
        if is_repealed(status):
            continue
        heading = str(row.get("headingIPS") or "").strip()
        if is_noisy_law_heading(heading):
            continue
        text = clip_text(str(row.get("textIPS") or ""))
        if not is_relevant(heading, min_chars=12):
            continue
        nd = str(row.get("pravogovruNd") or "").strip()
        number = str(row.get("docNumberIPS") or "").strip()
        source_id = nd or number or heading
        url = (
            f"http://pravo.gov.ru/proxy/ips/?docbody=&nd={nd}"
            if nd
            else "https://huggingface.co/datasets/irlspbru/RusLawOD"
        )
        docs.append(
            {
                "source": "hf:ruslawod",
                "source_id": source_id[:255],
                "title": heading or number or "нормативный акт",
                "text": f"{heading}\n{text}",
                "url": url,
                "source_uri": url,
                "dataset_id": "irlspbru/RusLawOD",
                "license": "cc-by-4.0",
            }
        )
        if len(docs) >= limit:
            break
    return docs


def _prepare_chunks(docs: list[dict[str, str]]) -> list[tuple[dict[str, str], list[str]]]:
    prepared: list[tuple[dict[str, str], list[str]]] = []
    seen: set[str] = set()
    for doc in docs:
        chunks = [chunk for chunk in chunk_text(doc["text"]) if keep_chunk(chunk)]
        chunks = dedup_chunks(chunks, seen)
        if chunks:
            prepared.append((doc, chunks))
    return prepared


def _print_preview(
    docs: list[dict[str, str]],
    prepared: list[tuple[dict[str, str], list[str]]],
) -> None:
    print(f"Документов после фильтра: {len(docs)}")
    print(f"Документов с чанками: {len(prepared)}")
    print(f"Чанков после min length/dedup: {sum(len(chunks) for _, chunks in prepared)}")
    for doc, chunks in prepared[:12]:
        print(f"- {doc['dataset_id']} | {doc['title'][:90]} | чанков {len(chunks)}")


async def _ingest(*, dry_run: bool, max_rows: int) -> None:
    limit = max(max_rows or int(settings.INGEST_MAX_ROWS), 1)
    docs = _law_docs(limit) + _wiki_docs(limit)
    prepared = _prepare_chunks(docs)
    _print_preview(docs, prepared)
    if dry_run:
        if not docs:
            raise SystemExit("Dry-run: выборка пустая. Проверьте сеть и фильтры HF.")
        print("Dry-run: embeddings и запись в БД не выполнялись.")
        return
    key = _api_key()
    if not key:
        raise SystemExit("Задайте OPENAI_API_KEY: без ключа embeddings не считаются.")
    if not prepared:
        raise SystemExit("Не удалось скачать релевантные строки датасетов.")
    from domains.ot.infrastructure.persistence.agent_rag_store import (  # noqa: E402
        SqlAlchemyKnowledgeSearch,
    )
    from infrastructure.postgres.session import session_maker  # noqa: E402
    from infrastructure.rag.embeddings import OpenAiEmbedder  # noqa: E402

    base_url = settings.OPENAI_BASE_URL.strip() or "https://api.openai.com/v1"
    model = settings.OPENAI_EMBEDDING_MODEL.strip() or "text-embedding-3-small"
    embedder = OpenAiEmbedder(key, base_url=base_url, model=model)
    stored = 0
    async with session_maker() as session:
        store = SqlAlchemyKnowledgeSearch(session)
        for doc, chunks in prepared:
            vectors = embedder.embed(chunks)
            if len(vectors) != len(chunks):
                raise SystemExit("Число embeddings не совпало с числом фрагментов.")
            for index, (chunk, vector) in enumerate(zip(chunks, vectors, strict=True)):
                await store.upsert_chunk(
                    source=doc["source"],
                    source_id=doc["source_id"],
                    chunk_index=index,
                    content=chunk,
                    metadata={
                        "title": doc["title"],
                        "url": doc["url"],
                        "source": doc["source"],
                        "source_uri": doc["source_uri"],
                        "dataset_id": doc["dataset_id"],
                        "license": doc["license"],
                    },
                    embedding=vector,
                )
                stored += 1
        await session.commit()
    print(f"Записано фрагментов: {stored} из документов: {len(prepared)}")


if __name__ == "__main__":
    args = _parse_args()
    asyncio.run(_ingest(dry_run=args.dry_run, max_rows=args.max_rows))
