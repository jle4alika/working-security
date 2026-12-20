# Волны post-MVP (пакеты A–F)

**Репозиторий:** `working-security`, ветка `dev`. **Координатор:** post-MVP очередь из [`mvp-ostatok-posle-volny.md`](mvp-ostatok-posle-volny.md).

## Правило миграций Alembic

Перед **любой** новой ревизией:

```bash
cd backend && poetry run alembic heads
```

Допустимо добавлять миграцию **только при ровно одной голове**. Эталон после MVP: `f3b4c5d6e7f8` (или новая голова предыдущей волны). Несколько heads → **только код**, миграцию не создавать; блокер описать в этой таблице.

| Проверка (2026-12-11, волна 2) | Значение |
|--------------------------------|----------|
| `alembic heads` | `f3b4c5d6e7f8` (одна голова) |
| `make test` (агент волны 2) | 238 passed |
| `make lint` (координатор после black) | OK |

**Post-MVP волна (A–F):** пакеты **A–F закрыты** (2026-12-11, **238** тестов). Дальше — глубина модулей AG-12…19, нормативы с диска заказчика, React §7.1.

## Статусы пакетов

| Пакет | Тема | Статус | Примечание |
|-------|------|--------|------------|
| **A** | Prod billing, `FOR UPDATE` webhook (AG-02) | **готово** | [Post-MVP пакет A billing](f48117e4-85e9-4181-b3fc-104c3824f890): `FOR UPDATE`, IP allowlist (env); `integraciya-yookassa.md`; R-016 закрыт |
| **B** | Работники, импорты org (AG-12, AG-21) | **готово** | [Post-MVP пакет B AG-12](e82f32a3-9a37-4eba-ae3f-ac36286a6376): `imports/{type}`, `imports/jobs/{id}`, валидация dept; 17 тестов пакета; alembic не меняли |
| **C** | М04 этап 3 — ZIP через реестр, org+анкета, golden пути | **готово** | [Post-MVP волна 2 E+C](9ee5ce44-1578-45e7-8fc8-4b33db329b6c): org+анкета, join `document_templates`, `test_golden_m04_zip_paths.py` |
| **D** | Пульт М15 radar/feed (AG-18) | **готово** | [Post-MVP пакет D М15](9baaa469-fc98-4dec-b06f-396cc0d34070): `/cockpit/…/radar`, `/feed`, M02/M05/M07 в tasks; `handoff-m15-pult.md` |
| **E** | AG-22 FK `user_id` billing/subscription | **закрыто (без миграции)** | [Post-MVP волна 2 E+C](9ee5ce44-1578-45e7-8fc8-4b33db329b6c). ORM и Alembic **согласованы**: FK `users.id` у `subscriptions`, `payments`, `trial_entitlements`, `user_profiles.user_id` **нет ни в моделях, ни в БД** — расхождения нет. Отдельная миграция FK — отложена (не блокер волны 2). Расхождение org FK (есть в `c8f91e2a4b7d`, нет в ORM) — вне scope пакета E (billing `user_id`). |
| **F** | Контракт admin-импорт приложения Г | **готово (волна 2)** | [`32-spravochniki-formy-import-prilozheniya.md`](32-spravochniki-formy-import-prilozheniya.md) — пайплайн validate/apply/job без файлов заказчика |

## Финальная проверка волны

После изменений пакетов волны:

- `cd backend && make lint`
- `cd backend && make test`
- `cd backend && poetry run python scripts/export_openapi.py`

Коммит — только по запросу координатора / владельца репозитория.

## Связанные документы

- [`plan-m04-polnyj-sostav.md`](plan-m04-polnyj-sostav.md) — нормативные пути М04, этапы 1–3+
- [`plan-zapusk-agentov-ustaneniye.md`](plan-zapusk-agentov-ustaneniye.md) — AG-01…AG-22