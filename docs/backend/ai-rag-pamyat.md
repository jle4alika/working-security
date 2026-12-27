# RAG, память и поиск учебного чата М20

Офлайн-база знаний в PostgreSQL + pgvector. Нормативный корпус заказчика сюда **не** кладётся: HF-датасеты — только общий русскоязычный supplement. Ответ работнику по-прежнему опирается на `published_steps`.

Выбор датасетов, лицензии и лимиты: [`ai-rag-datasety.md`](ai-rag-datasety.md).

## Что включить

1. Postgres с расширением `vector`. В compose образ по умолчанию: `pgvector/pgvector:pg16` (`POSTGRES_IMAGE`). Уже запущенный `postgres:16` без расширения нужно пересоздать контейнер `db` на новый образ (том данных можно оставить).
2. Миграции: `cd backend && make migrate` (голова `d5e6f7a8b9c1`).
3. В `backend/.env`:

```env
OPENAI_API_KEY=sk-...
OPENAI_EMBEDDING_MODEL=text-embedding-3-small
RAG_TOP_K=5
RAG_MIN_SCORE=0.32
WEB_SEARCH_ENABLED=true
INGEST_MAX_ROWS=12
```

Без `OPENAI_API_KEY` чат остаётся заглушкой по тексту курса: embeddings, RAG и веб-поиск не вызываются.

`LLM_API_KEY` по-прежнему принимается как запасной ключ той же OpenAI-совместимой схемы.

`RAG_MIN_SCORE` — порог cosine similarity. Фрагменты ниже порога не передаются модели и не попадают в `citations[]`.

## Ingest (не на каждый запрос)

```bash
cd backend
# сначала проверка выборки без ключа и без БД
poetry run python scripts/ingest_knowledge_hf.py --dry-run --max-rows 2
# первый рабочий прогон
INGEST_MAX_ROWS=12 poetry run python scripts/ingest_knowledge_hf.py
```

Скрипт читает HuggingFace datasets-server `/filter` (без пакета `datasets` и без скачивания parquet):

| Датасет | Зачем | Лимит |
|---------|--------|--------|
| `irlspbru/RusLawOD` | действующие акты: ТК РФ, правила по охране труда, СИЗ, СОУТ | `INGEST_MAX_ROWS` документов после фильтра |
| `wikimedia/wikipedia` `20231101.ru` | статьи с заголовками про охрану труда и смежные темы | `INGEST_MAX_ROWS` после фильтра |

`sberquad` и `russian_instructions` больше не загружаются: см. аудит в [`ai-rag-datasety.md`](ai-rag-datasety.md).

Чанки ~800 символов, overlap 120. Короткий хвост короче 80 символов отбрасывается. Повторный запуск делает upsert по `(source, source_id, chunk_index)`. В metadata: `title`, `url`, `source_uri`, `dataset_id`, `license`.

Полные дампы Википедии и RusLawOD не качаются. Документ длиннее 16 000 символов обрезается до ingest.

## Как отвечает чат

`POST /api/v1/public/courses/{token}/messages` (`action=chat`) и кабинет `POST /api/v1/orgs/{org_id}/chatbot_courses/{course_id}/messages`:

1. `think` — вопрос и опубликованные шаги.
2. `retrieve_rag` — top-k из `knowledge_chunks`, если есть ключ; слабые совпадения ниже `RAG_MIN_SCORE` отбрасываются. В `steps[].detail` видно число фрагментов и названия источников, без текста чанка.
3. `search_web` — DuckDuckGo lite/html, если `WEB_SEARCH_ENABLED=true` и вопрос слабо покрыт курсом.
4. `generate` — модель с системным промптом `ot_assistant_v1`.

В ответе: `agent_status`, `steps[]`, `citations[]`. История последних сообщений хранится в `course_dialog_states`. Краткая заметка хода пишется в `agent_memory`. Суммаризация длинной сессии через LLM — TODO.

Промпт: `backend/api/data/agent_prompts/ot_assistant_v1.yaml` (версия 2: цитаты, отказ без контекста, это не юридическая консультация). Если в `agent_prompt_templates` лежит предыдущая версия того же `code`, при следующем обращении подхватывается YAML и пишется новая активная строка.

## Ограничения

- Не fine-tune.
- Не подставлять вымышленные номера статей.
- Веб-сниппеты — цитаты с URL, не официальный текст нормы.
- Википедия — справка, не замена акту закона.
- CI не скачивает HF и не ходит в OpenAI.
