# Организации и контекст кабинета

**ТЗ:** §5.2, §5.3, §6.2 (пробный доступ и организации), §12 (поля организации — У).

## Домен `domains/organizations`

### Сущности

- `Organization` — реквизиты (поля — приложение Д/У), `owner_user_id`, статус active/archived.
- `UserOrganizationContext` — выбранная организация в сессии/профиле.
- Связь с подпиской: `SubscriptionOrganizationUsage` — счётчик активных org vs `tariff.org_limit`.

### Application use-cases

| Use-case | Описание |
|----------|----------|
| `CreateOrganization` | после регистрации/тарифа; проверка лимита |
| `ListOrganizations` | все org пользователя |
| `SetActiveOrganization` | рабочий контекст для API |
| `GetOrganizationSummary` | общие сведения для документов |

### Правила

- Запись любого модуля М01–М21 содержит `organization_id`.
- Переключение org не смешивает данные (тест приёмки §11).
- Пульт (М15) читает все org пользователя — отдельный scope в сервисах.

## API (план)

| Метод | Путь |
|-------|------|
| GET | `/api/v1/organizations` |
| POST | `/api/v1/organizations` |
| GET | `/api/v1/organizations/{id}` |
| PATCH | `/api/v1/organizations/{id}` |
| POST | `/api/v1/organizations/active` — body: organization_id |
| GET | `/api/v1/organizations/active` |

Заголовок `X-Organization-Id` или только cookie/session — решение с фронтом; backend валидирует принадлежность.

## «Моя подписка» (часть API)

См. `05-billing-tarify-podpiska.md`:

- GET `/api/v1/subscription/me` — тариф, пробный период, ожидающая активация купленного тарифа, контакты менеджера (спец. обслуживание).

## Миграции

- `organizations`, FK на users, индексы (owner_user_id).
- Постепенное добавление реквизитных полей по приложению Д.

## Изоляция (§9.1)

Repository base: `get_by_id_for_user(org_id, user_id)`; нарушение → `ForbiddenError` (добавить в `common.exceptions`).

## Открытые вопросы (У)

- Обязательность полей, архив, удаление, импорт org, поведение при превышении лимита — параметризовать в `OrganizationPolicy` (application), значения из БД/админки.