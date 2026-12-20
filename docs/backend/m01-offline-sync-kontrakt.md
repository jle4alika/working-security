# М01: контракт офлайн-синхронизации

**Ветка:** `dev`. IndexedDB и очередь на клиенте в этом заходе не делались. Ниже — фактический серверный контракт, чтобы фронт мог опереться на него позже.

## Ручка

`POST /api/v1/orgs/{org_id}/audits/sync`

- Auth: JWT или cookie.
- Доступ: `require_org_access` + модуль `M01`.
- Тело: `{ "items": [ … ] }`. Пустой `items` допустим.

Каждый элемент `items`:

| Поле | Смысл |
|------|--------|
| `client_id` | Стабильный id клиента. Нет поля — сервер всегда создаёт новую проверку |
| `title`, `status` | Поля проверки; без `title` — «Офлайн проверка» |
| `updated_at` | Метка клиента: ISO-8601 или unix-секунды |
| `item_results` | Массив пунктов: `client_id`, `checklist_item_id`, `answer`, `legal_basis` или `basis`, `penalties`, `photo_file_ids` |

Ответ:

```json
{
  "synced": [{ "client_id": "…", "server_id": "uuid", "action": "created|updated" }],
  "skipped": [{ "client_id": "…", "server_id": "uuid", "reason": "conflict_server_kept" }],
  "synced_count": 0
}
```

## Конфликты

Политика по умолчанию: last-write-wins (`domain/audit/policies.py`).

- Нет `client_id` — создание.
- `client_id` новый для org — создание, `client_id` сохраняется.
- Запись уже есть, у входящего нет `updated_at` — сервер оставляет свою версию (`conflict_server_kept`).
- Обе метки есть — побеждает более новая или равная клиентская.

Фото в batch не загружаются: сначала `POST …/audits/{audit_id}/photos`, затем id файлов в `photo_file_ids`.

## Что не входит в этот контракт

- Очередь IndexedDB, повтор при обрыве сети, UI «синхронизировать».
- Идемпотентность повторной загрузки одного и того же фото.
- Полный Word приложения Б.

Код: `presentation/v1/audit/routers.py` (`audit_sync`), `domains/ot/infrastructure/persistence/audit_offline_sync.py`.
