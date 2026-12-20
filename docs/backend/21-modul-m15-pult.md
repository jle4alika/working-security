# М15 — Пульт специалиста

**ТЗ:** §7 М15, §8.1, §6.2 (доступ в trial), §12 (веса — У).

## Домен `domains/cockpit`

### Назначение

Read-model: агрегирование показателей всех организаций пользователя без дублирования ввода.

### Сущности / projection

- `DirectionScore` — направление (обучение, медосмотры, …), value 0–100, weight.
- `GlobalIndex` — средневзвешенный; перераспределение весов при отсутствии данных/тарифа.
- `CockpitTask` — просрочка / 7 дней.
- `ActivityFeed` — 90 дней.

### Application

- `RecalculateCockpit(user_id)` — Celery beat или on-demand после событий модулей.
- Пороги UI: 80 / 60 — константы presentation или config.
- Word сводка руководителю.

### API

| GET | `/api/v1/cockpit/summary` |
| GET | `/api/v1/cockpit/tasks` |
| GET | `/api/v1/cockpit/orgs/{org_id}/radar` |
| GET | `/api/v1/cockpit/feed` (+ опционально `?organization_id=`) |
| GET | `/api/v1/cockpit/orgs/{org_id}/feed` |
| POST | `/api/v1/cockpit/reports/summary-word` — краткая Word-сводка в `files`; скачивание `GET /api/v1/cockpit/files/{file_id}` |
| POST | `/api/v1/cockpit/orgs/{org_id}/share` — публичная ссылка руководителю (`expires_at`, TTL `PUBLIC_COCKPIT_SHARE_TTL_DAYS`) |
| GET | `/api/v1/public/cockpit-reports/{token}` — снимок radar/feed без лишних ПДн; истёкший токен → 404 |

Контракт полей и `empty_reason`: [`handoff-m15-pult.md`](handoff-m15-pult.md).

### Интеграция со слоями

Подписаться на RabbitMQ: `deadline.changed`, `training.completed`, … — обновление materialized view или таблицы `cockpit_snapshots`.

### У

Точные веса и знаменатели — таблица `cockpit_weights` (приложение В), не хардкод.