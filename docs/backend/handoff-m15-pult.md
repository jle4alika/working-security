# Handoff — М15 Пульт (пакет D, radar + feed)

**Базовый префикс:** `/api/v1/cockpit`  
**Auth:** Bearer, gate `require_module("M15")`.  
**Организация:** path `org_id` проверяется `require_org_access` → чужой org **403** `{"detail":"Организация не найдена или недоступна"}`.  
**Query `organization_id` на `/feed`:** та же политика 403 при чужом UUID.

## Эндпоинты

| Метод | Путь | Назначение |
|-------|------|------------|
| GET | `/summary` | Сводка пользователя (глобальные `directions` в snapshot, `tasks`) |
| GET | `/tasks` | Очередь дел |
| GET | `/orgs/{org_id}/radar` | «Лепестки» и проблемы по одной организации |
| GET | `/feed` | Лента за 90 дней по всем org пользователя |
| GET | `/feed?organization_id={uuid}` | Лента, фильтр по org |
| GET | `/orgs/{org_id}/feed` | Лента по org (эквивалент query) |
| POST | `/reports/summary-word` | Краткая Word-сводка → `{file_id, download_path}` |
| GET | `/files/{file_id}` | Скачивание файла пульта владельцем (`organization_id` пустой) |
| POST | `/orgs/{org_id}/share` | Публичная ссылка руководителю: `{public_url, expires_at}`; TTL `PUBLIC_COCKPIT_SHARE_TTL_DAYS`; чужая org → **403** |
| GET | `/api/v1/public/cockpit-reports/{token}` | Снимок radar/feed без auth; нет/истёк токен → **404** |

## `GET …/radar` — форма ответа

- `organization_id` (string UUID)
- `global_index` — `number | null` (null, если нет ни одного направления со значением; **не подставлять 0**)
- `directions` — ключи: `training`, `medical`, `prescriptions`, `audit`
  - каждое: `{ value, status, weight, empty_reason?, metrics? }`
  - `status`: `ok` | `warning` | `attention` | `no_data`
  - `value`: 0–100 или `null` при `no_data`
- `weights_note` — пока `equal_weights_no_config_rules` (нет `config_rules`)
- `problems` — массив `{ kind, count, severity }`
- `expense_forecast` — `{ status: "no_data", empty_reason: "expense_forecast_not_implemented" }`

### Источники направлений (read-model, без фоновых воркеров)

| Направление | Источник | Если нет данных |
|-------------|----------|-----------------|
| `prescriptions` | М02: открытые нарушения, просрочка по `due_date` | `no_prescription_rounds` / `no_open_prescription_violations` |
| `training` | М05: `next_due_date` / `valid_until` / `due_date` в `payload` сессии; метрики М07 `blocks_training` | `no_training_sessions` / `training_due_dates_not_in_payload` |
| `medical` | — | `medical_overdue_not_computed` |
| `audit` | — | `audit_overdue_not_computed` |

## `GET …/tasks` / `summary.tasks`

Порядок: `event_tasks` из `cockpit_snapshots` (события `incident.created`, `work_permit.issued` in-process), затем вычисленные просрочки:

- `prescription_overdue` (M02), `training_overdue` (M05), `timesheet_blocks_training` (M07, 7 дней)

Поля задачи: `id`, `kind`, `title`, `status`, `organization_id?`, `source_module?`, `due_date?`, `employee_id?` (M07).

Если нет org у пользователя — одна onboarding-задача. **Нет** искусственной «Проверьте показатели».

## `GET …/feed`

- `days`: 90
- `events`: `{ id, occurred_at, kind, title, organization_id }`, сортировка по `occurred_at` desc
- `kind`: `incident`, `work_permit`, `prescription_overdue`
- Нет org → `events: []`, `empty_reason: "no_organizations"`

## Snapshot

Таблица `cockpit_snapshots`: `user_id` unique, `directions`, `event_tasks` (JSONB). Пересчёт radar/feed — on-demand из БД модулей, **новые миграции не требуются**.

## Публичная ссылка руководителю

`POST /api/v1/cockpit/orgs/{org_id}/share` пишет токен в `public_share_tokens` (`resource_type=cockpit`, `resource_id=org_id`). Ответ: `public_url` = `/api/v1/public/cockpit-reports/{token}`, `expires_at`.

`GET /api/v1/public/cockpit-reports/{token}` без Bearer. Состав: `organization_id`, `organization_name`, `radar` (`global_index`, `directions` без `metrics`, `problems`, `weights_note`), `feed` (`days`, события только `occurred_at` + `kind`). Нет ФИО, `employee_id`, заголовков происшествий/нарядов. UI: `/p/cockpit/:token`.

## Тесты

`backend/tests/api/test_cockpit_m15.py`, `backend/tests/unit/domains/ot/test_cockpit_read_model.py`, `backend/tests/unit/domains/cockpit/test_share_policy.py`.

## Не в пакете D

- Rabbit-консьюмер пересчёта (только API read-model)
- Прогноз расходов, мед/аудит просрочки — явный `no_data`
- Полный макет Word приложения Б