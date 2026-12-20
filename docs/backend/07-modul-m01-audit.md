# М01 — Аудит по чек-листу

**ТЗ:** §7 М01, §8 (аудит → план), §10.1 (редактирование пунктов админом), §11.

## Домен `domains/audit`

### Сущности

- `AuditInspection` — org, дата, статус, блоки отраслей.
- `AuditItemResult` — пункт чек-листа, ответ, основание, штрафы (ДЛ/ИП/ЮЛ), фото.
- `AuditChecklistItem` — справочник (версия), редактируется админом §10.1.
- `ViolationRemediationPlan` — план устранения.
- `ManagerShareLink` — публичный доступ руководителю без регистрации.

### Application

| Use-case | Детали |
|----------|--------|
| CRUD проверок | автосохранение, несколько проверок на org |
| Offline sync | клиент шлёт batch; сервер разрешает конфликты (У) |
| Photo attach | storage + сжатие (Celery) |
| Dynamics | просрочка устранения, контроль |
| Export Word | шаблон: титул, оглавление, диаграммы, штрафы, план |
| Admin CRUD checklist | отдельный admin router |

### API (план)

Prefix `/api/v1/orgs/{org_id}/audits/…`

- CRUD inspections, items, photos upload (multipart).
- POST sync — offline queue.
- POST `{id}/documents/word`.
- GET public `/api/v1/public/audit-reports/{token}` — share link.

### БД

Большой справочник пунктов (>1000) — партиции или отдельная БД; индексы по industry_block, edition_id.

### Зависимости

- Files infrastructure, document_generation.
- М16: мероприятия из нарушений.

### Контракт офлайн-синхронизации (сервер)

`POST /api/v1/orgs/{org_id}/audits/sync` — auth + org + модуль M01.

Тело: `{ "items": [ { "client_id"?, "title"?, "status"?, "updated_at"?, "item_results"?: [ { "client_id"?, "checklist_item_id"?, "answer", "legal_basis"|"basis", "penalties", "photo_file_ids", "updated_at"? } ] } ] }`.

Ответ: `{ "synced": [{ "client_id", "server_id", "action": "created"|"updated" }], "skipped": [{ "client_id", "server_id", "reason": "conflict_server_kept" }], "synced_count" }`.

Политика по умолчанию — last-write-wins по `updated_at` (ISO-8601 или unix). Нет метки у клиента при существующей серверной записи → сервер сохраняется. Фото в sync не загружаются: сначала `POST …/audits/{id}/photos`, затем id в `photo_file_ids`. Клиентская очередь IndexedDB — отдельный контур фронта (`M01-OFFLINE`). Подробнее: [`m01-offline-sync-kontrakt.md`](m01-offline-sync-kontrakt.md).

### У (§7, §12)

Справочник, варианты ответов, суммирование штрафов, конфликт sync, срок ссылки — политики в `domain/policies.py` с конфигом из приложения В.

### Тесты

Офлайн sync + Word содержит org; чужой user → 403.