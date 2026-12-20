# План работ агентов (backend, ветка `dev`)

**Статус: планирование v2** (2026-12-11). Актуальный запуск — [`plan-zapusk-agentov-ustaneniye.md`](plan-zapusk-agentov-ustaneniye.md): 22 агента AG-01…AG-22, сверка с кодом, ложно закрытые R-*. Таблица волн ниже — история handoff, не очередь работ.

Координация параллельных доработок P0–P3 и оплаты. Сверка с `audit-dorabotki.md` и `zhurnal-realizacii.md`.

## Волны

| Волна | Фокус | Агент / зона | Статус handoff (2025-12-11) |
|-------|--------|--------------|-----------------------------|
| P0 | Изоляция org, HTTP 404/403, лимит org | security, audit public, CRUD filters | **закрыто** (R-001…R-004, тесты `test_p0_security.py`) |
| P1 | М01: модель, offline, фото, Word | `domains/audit`, audit routers | частично (скелет sync/share/word + files) |
| P2 | Шаблоны, `files`, Celery-генерация | document_generation, `FileAccessService` | задел (реестр, локальное хранилище, optional `?async`) |
| P3 | Слои, ЮKassa, тесты приёмки | billing persistence, payments infra | частично (`BillingApplication`, mock + webhook; import-linter зелёный) |

## Правила слияния

- Presentation не тянет ORM напрямую для новых фич — вынос в `domains/ot/infrastructure/persistence/`.
- Контракты `import-linter`: порты оплаты в `common/ports/payments.py`.
- OpenAPI: после изменения роутов — `backend/scripts/export_openapi.py` → `backend/docs/openapi.json`.
- Без git commit из агентских прогонов, пока не согласован handoff.

## Следующие шаги

Очередь и критерии — в [`plan-zapusk-agentov-ustaneniye.md`](plan-zapusk-agentov-ustaneniye.md). Кратко: сначала AG-01…AG-06 (trial при оплате, webhook, истечение, М01, async-файл, публичная ссылка).

## Связанные файлы

- `docs/backend/handoff-frontend.md` — контракт для UI.
- `docs/backend/audit-dorabotki.md` — реестр R-001…R-018.
- `docs/backend/plan-zapusk-agentov-ustaneniye.md` — план запуска v2.