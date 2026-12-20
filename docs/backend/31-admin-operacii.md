# Административные операции

**ТЗ:** §10.1, §6.4 (обработка заявок), части §7 (справочники).

## Домен `domains/admin`

Отдельные роли оператора (не путать с `is_superuser` fastapi-users до согласования приложения Д).

### Подтверждённые use-cases

| Операция | Затрагивает |
|----------|-------------|
| Обработка заявок, подключение подписки | `leads`, `billing` |
| Спец. тариф, проверка основания | `billing` pricing overrides |
| Редактирование аудит-чеклиста, оснований, штрафов | `audit` справочники |
| Границы уровней риска | `risk_assessment` |
| Мероприятия СФР 347н/497н | `sfr` |
| Импорт справочников приложений Б/Г | `reference_import_jobs` |

### API

Prefix `/api/v1/admin/*` — JWT.

| Роль | Где | Поведение |
|------|-----|-----------|
| `users.is_superuser` | все `/admin/*` | полный доступ (POST/PATCH/DELETE) |
| `user_profiles.is_operator` | GET read-only | заявки, чек-лист, издания, риск, СФР-справочник, **`GET /admin/audit-log`**, статус job импорта |
| иначе | — | 403 |

Миграция: `f3b4c5d6e7f8` — колонка `user_profiles.is_operator`.

- Leads queue, approve subscription, set special price.
- CRUD checklist items: **POST** create, **POST** import JSON/CSV (`/import` и `/import/file`), **PATCH**, **DELETE** `/admin/audit-checklist/{id}`.
- PATCH risk thresholds.
- CRUD sfr activities: **POST** create, **PATCH** `{activity_id}` (код неизменяем), **DELETE** `{activity_id}`.
- **`GET /admin/audit-log`** — постраничное чтение журнала (`limit`, `offset`, фильтры `actor_user_id`, `action`).
- **`POST /admin/reference-imports/{kind}/validate|apply`**, **`GET /admin/reference-imports/jobs/{id}`** — каркас импорта приложений Б/Г; неизвестный `kind` → 404. Apply пишет job; в `stats.committed_to_target` остаётся **`false`**, пока нет схем заказчика.

### Уведомление по заявкам

`POST /api/v1/public/leads/connection` и `POST /api/v1/public/leads/special-tariff` после сохранения шлют письмо оператору через SMTP-порт.

- Получатель: `SMTP_OPERATOR_EMAIL`, если пусто — `SMTP_FROM_EMAIL`.
- При `SMTP_ENABLED=false` письмо не уходит на сервер, репозиторий пишет лог.
- Сбой SMTP не отменяет создание заявки (ошибка в логе).

### Аудит

Все POST/PATCH/DELETE логировать в `audit_log`, включая `admin.audit_checklist.delete` и `admin.sfr_activity.delete`.

### UI

Панель `/admin`: чек-лист (создание, импорт JSON/CSV, удаление), мероприятия СФР (удаление), страница `/admin/reference-imports` (validate, apply, статус job). OpenAPI — источник контракта.

### Этапы

1. RBAC middleware.
2. Ручки заявок и подписок.
3. Контент-справочники по мере готовности модулей.
4. Волна 2: DELETE СФР, UI чек-листа и импорта, письмо оператору по leads.
