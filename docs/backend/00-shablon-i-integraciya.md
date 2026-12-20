# Подключение шаблона fastapi-architecture

Документ для проекта **working-security** (платформа охраны труда, аналог УРСОТ). Исходный шаблон: `/home/jle4alika/PycharmProjects/fastapi-architecture/backend`.

## Цель интеграции

Перенести каталог `backend/` шаблона в корень `working-security` (или оставить как подпапку `backend/` — единообразно с шаблоном) и наращивать **вертикальные домены** под модули М01–М21, биллинг, организации и общие справочники. Клиент (веб-кабинет) — отдельный репозиторий; здесь только API, БД, фоновые задачи и интеграции.

## Сопоставление ТЗ и архитектуры

| Область ТЗ | Пакеты шаблона | Примечание |
|------------|----------------|------------|
| Разделы 5–6 (аккаунт, подписка, ЮKassa) | `domains/users` (расширить), новые `domains/billing`, `domains/organizations` | ACL fastapi-users в infrastructure |
| М01–М21 | `domains/audit`, `domains/prescriptions`, … по одному слайсу на модуль | Общие сущности — отдельные домены (`employees`, `workplaces`) |
| Раздел 8 (связи данных) | application-сервисы + события RabbitMQ после commit | Без дублирования реестра работников |
| Раздел 9 (изоляция) | middleware/dependencies + проверка в каждом use-case | Tenant = user + organization_id |
| Раздел 10.1 (админ) | `domains/admin` + отдельные роли (уточнить в приложении Д) | Не смешивать с fastapi-users «superuser» без согласования |
| Документы Word/Excel/XML | `infrastructure/document_generation` + Celery | Тяжёлые генерации — вне HTTP-потока |
| Импорты (1С, СОУТ, Минтруд) | `infrastructure/importers` + доменные парсеры | Схемы — приложение Г ТЗ |

## Структура каталогов (после интеграции)

```text
working-security/
  backend/                    # копия/потомок fastapi-architecture/backend
    pyproject.toml
    Makefile
    alembic/
    deploy/
    docs/                     # локальные заметки по беку (опционально)
    api/
      app.py                  # composition root
      core/                   # settings, logging
      common/                 # AppError, NotFoundError, BaseDTO
      infrastructure/         # postgres, redis, rabbit, celery, smtp, cache
      domains/
        users/                # эталон + расширения профиля
        organizations/
        billing/
        employees/            # общий реестр М05 и связи
        …                       # слайсы М01–М21
      presentation/
        v1/
          router.py           # агрегатор /api/v1
          <feature>/          # routers.py, dependencies.py, request schemas
    tests/
```

Корневые **продуктовые** спецификации backend: `working-security/docs/backend/` (этот набор MD).

## Луковичная архитектура и SOLID

Правила импортов из шаблона (`make lint` → import-linter):

```text
HTTP  →  application  →  domain  ←  infrastructure (реализация портов)
```

| Принцип | Как применять в проекте |
|---------|-------------------------|
| **S** | Один application-service на use-case группу; не «god service» на весь М05 |
| **O** | Новый модуль — новый `domains/<name>`, а не правки чужого domain |
| **L** | Репозитории и UoW реализуют ABC из `application/ports.py` |
| **I** | Узкие порты: `EmployeeQueryPort`, `DocumentRenderPort`, не один «Database» |
| **D** | presentation зависит от `AbstractXxxService`, не от SQLAlchemy |

**Domain:** dataclass-сущности, методы с инвариантами, `errors.py` (наследники `AppError` / `NotFoundError`). Без FastAPI, Pydantic Request, ORM.

**Application:** orchestration, транзакции через UoW, DTO только под реальные JSON-ответы.

**Infrastructure:** ORM-модели, `orm_mapper`, repository, uow; адаптеры ЮKassa, почты, генерации файлов.

**Presentation:** роутеры, `Depends`, маппинг query/path → вызов service; HTTP-коды — глобальные handlers + доменные ошибки.

Эталон копирования файлов: `domains/users` + `presentation/v1/users` (см. шаблон `docs/ADDING_A_FEATURE.md`).

## Мультитенантность (организация + специалист)

Из ТЗ §5.2, §9.1:

- Каждая бизнес-запись привязана к `account_id` (владелец кабинета) и `organization_id` (рабочий контекст).
- В **каждом** use-case чтения/записи: проверка, что организация принадлежит текущему пользователю и входит в лимит тарифа.
- Пульт (М15) агрегирует несколько организаций — отдельные read-model/query без обхода изоляции.

Рекомендуемая dependency: `get_current_organization_id` + декоратор/миксин в базовом repository (`filter_by owner and org`).

## Миграции

| Действие | Команда |
|----------|---------|
| Применить | `make migrate` |
| Новая ревизия | `make revision msg="…"` |
| Откат | `make migrate-down` |

Порядок внедрения схемы:

1. Пользователь, согласия, расширенный профиль (ТЗ §5.1).
2. Тарифы, подписка, пробный период, лимиты организаций (§6).
3. Организация и справочники подразделений/должностей.
4. Общий реестр работников (ядро для М05–М09, М14, М19–М20).
5. Домены М01–М21 по приоритету внедрения (см. `01-obzor-i-granicy-backend.md`).
6. Админские таблицы (аудит-чеклист, штрафы, границы риска, СФР — §10.1).

Каждая новая ORM-модель — импорт в `alembic/env.py` по образцу `UserModel`.

## Исключения по слоям

| Слой | Тип | Пример | HTTP (handler) |
|------|-----|--------|----------------|
| domain | `InvalidPasswordError`, свои `AppError` | пустой заголовок заметки | — |
| application | `NotFoundError`, `ForbiddenError` (добавить в common при необходимости) | чужая организация | 404 / 403 |
| infrastructure | обёртка внешних ошибок → `AppError` | сбой ЮKassa | 502 / 400 по политике |
| presentation | только валидация формата Request | неверный UUID | 422 FastAPI |
| fastapi-users ACL | `InvalidPasswordException` | слабый пароль при регистрации | 400 (библиотека) |

Глобальная регистрация в `app.py`: `NotFoundError` → 404, `AppError` → код из атрибута/маппинга, прочее → 500.

Доменные модули **не** импортируют `HTTPException`.

## Асинхронность и очереди

| Сценарий ТЗ | Механизм шаблона |
|-------------|------------------|
| Письмо восстановления пароля, чеки | SMTP / webhook handler |
| Генерация больших Word/Excel, пакет М04 | Celery task |
| Синхронизация офлайн-аудита (М01) | API + фоновая сверка конфликтов |
| События «срок истёк» → пульт | RabbitMQ consumer или Celery beat |

Публикация в RabbitMQ — **после** `uow.commit()` в application.

## API-конвенции

- Префикс: `/api/v1` только в `presentation/v1`.
- OpenAPI: `/api/openapi.json`; коллекции Postman собирать по доменам (auth, billing, organizations, m01-audit, …).
- Публичные ручки без JWT: витрина тарифов, заявки, ссылки руководителя, QR экзамена/курса — отдельные роутеры с rate limit (Redis).

## Шаги подключения в репозиторий

1. Скопировать `fastapi-architecture/backend` → `working-security/backend`.
2. Обновить `pyproject.toml` name/description, `.env.example` (ЮKassa, хранилище файлов, captcha).
3. Переименовать title в `app.py`, подключить новые роутеры в `presentation/v1/router.py`.
4. Настроить `deploy/` под среду заказчика (РФ, хранение данных).
5. Прогнать `make lint && make test` после каждого нового домена.

## Связанные документы

- `01-obzor-i-granicy-backend.md` — объём и очерёдность.
- `28-obshchie-svyazi-dannyh.md` — сквозные сущности.
- `29-integracii-vneshnie.md` — ЮKassa, 1С, ФГИС и др.
- Модули `07-modul-m01-audit.md` … `27-modul-m21-oborudovanie.md`.