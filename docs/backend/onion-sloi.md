# Слои backend: луковичная архитектура

Куда класть новый код в `backend/api`. Зависимости только внутрь: внешний слой может знать внутренний, внутренний не знает внешний.

```text
presentation  →  infrastructure  →  application  →  domain
                      │                  │              │
                      └──────────────────┴──────────────┘
                         infrastructure и application
                         оба опираются на domain
```

`presentation` — самый внешний слой. `domain` — центр. `infrastructure` реализует порты и не тянет HTTP.

Проверка: `make lint` (black + import-linter) из каталога `backend/`.

## Куда класть новый код

| Что появилось | Куда | Чего там нет |
|---------------|------|----------------|
| Сущность, инвариант, статусная машина, расчёт, ошибка домена, порт репозитория | `api/domain/<область>/` | SQLAlchemy, FastAPI, HTTP, Celery, Pydantic-схемы запроса |
| Сценарий и DTO ответа | `api/application/<область>/` | SQL, роутеры, ORM. Импорт только `domain`, `common` и стандартной библиотеки |
| ORM, репозиторий, файл, платёж, фоновая запись | `api/domains/ot/infrastructure/` или технический `api/infrastructure/` | Импорт `presentation`. Запросы не пишутся в роутере |
| Роутер, тело запроса, код ответа, сборка зависимостей | `api/presentation/v1/<ручка>/` | Бизнес-правила и `select()` в теле ручки |

Общие ошибки и базовые порты, которые не принадлежат одной области, остаются в `api/common/`. Настройки — в `api/core/`.

### domain

Примеры уже лежащего кода: `domain/organizations/entities.py`, `domain/organizations/policies.py`, `domain/organizations/repository.py`, `domain/billing/policies.py`, `domain/audit/policies.py`, `domain/timesheet/ports.py`.

Порт репозитория описывает, что нужно сценарию, и возвращает сущности, не строки ORM и не JSON.

### application

Сценарий оркестрирует сущности и порты. Пример: `application/organizations/service.py` и `application/organizations/dto.py`.

DTO — форма ответа сценария. Схема HTTP-запроса живёт в presentation.

Если функция только проверяет инвариант и не собирает ответ API, это domain, не application.

### infrastructure

SQL, который использует модели из `domains/ot/infrastructure/models.py`, лежит рядом с моделями:

`api/domains/ot/infrastructure/persistence/`.

Там же адаптеры, которые реализуют порты domain и application (`organization_repository.py`, `organization_uow.py`, `billing_application.py`, `subscription_service.py`).

Технические адаптеры без продуктовых моделей — в `api/infrastructure/` (postgres, redis, файлы, ЮKassa, celery). Этот пакет не импортирует `domains` и `presentation`.

### presentation

Роутер вызывает сервис из application. Сборка UoW и шлюза — в `dependencies.py` этой ручки (composition root), не в сценарии.

Пример: `presentation/v1/organizations/dependencies.py` создаёт `OrganizationUnitOfWork` и отдаёт `OrganizationService`.

В теле ручки нет правил тарифа и нет запроса к таблицам. Существующие ручки модулей М01–М21 ещё содержат SQL; новый код так не пишется. Вынос этих запросов из роутеров — отдельный заход, не распил `domains/ot` на 21 пакет.

## Что не создавать

- Каталоги `features/` и `slices/`.
- Новый пакет `domains/<фича>/{domain,application,infrastructure}` — это вертикальный срез, не луковица.
- Перенос всего `domains/ot` в 21 домен (R-014) этим шагом не делается. Модели остаются в `domains/ot/infrastructure/models.py`.

Два уже собранных пакета не переезжают:

- `domains/users` — аккаунт и fastapi-users, слои внутри этого пакета.
- `domains/ot` — модели и SQL-адаптеры продукта.

## Зависимости, которые держит import-linter

- `domain` не импортирует `application`, `infrastructure`, `presentation`, `domains`, FastAPI, SQLAlchemy, Celery.
- `application` не импортирует `infrastructure`, `presentation`, `domains`, FastAPI, SQLAlchemy, Celery.
- `domains.ot.infrastructure` не импортирует `presentation`.
- `infrastructure` (технический пакет) не импортирует `domains` и `presentation`.
- `common` не импортирует слои продукта.
- `domains.users.domain` и `domains.users.application` по-прежнему без ORM и HTTP.
- `domains.ot.application` не импортирует SQLAlchemy и `domains.ot.infrastructure`.

## Как провести одну новую ручку

1. Инвариант и порт — в `api/domain/<область>/`.
2. Сценарий и DTO — в `api/application/<область>/`. Сценарий принимает порт, не сессию.
3. SQL-реализация порта — в `api/domains/ot/infrastructure/persistence/`, если нужны модели `ot`.
4. Роутер и `Depends` — в `api/presentation/v1/<ручка>/`.
5. `make lint` и тест затронутого сценария.

## TODO: RABBIT-WORKER

Консьюмеры пульта М15 вне процесса API не вынесены. Сейчас `incident.created` и `work_permit.issued` обрабатываются in-process (`infrastructure/events/cockpit_handlers.py`), radar/feed считаются on-demand в `cockpit_read_model`. Отдельный воркер пересчёта snapshot не добавлялся, чтобы не менять текущие GET `/cockpit/*`. Следующий заход: очередь, идемпотентный consumer, пересчёт `cockpit_snapshots` без SQL в presentation.

## SQL-APP-LAYER (пилот)

`GET /api/v1/cockpit/feed?organization_id=` больше не держит `select(OrganizationModel)` в роутере: проверка владельца — `require_owned_organization` в `cockpit_read_model`.

Роутеры М08 `medical`, М09 `vaccination`, М10 `risk_assessment` и М12 `ppe` не содержат `select(` в сценариях сущности: SQL в `medical_store`, `vaccination_store`, `risk_assessment_store`, `ppe_store`. Остальные ручки М01–М21 с SQL в presentation (в т.ч. exports М18–М21) этим шагом не переписывались.

**RABBIT-WORKER (без изменений):** отдельный consumer не добавлялся — см. блок TODO выше; in-process handlers сохранены.
