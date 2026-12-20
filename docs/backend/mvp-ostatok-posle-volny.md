# MVP: остаток после запуска агентов (координатор)

**Дата:** 2026-12-11. **Baseline:** **241** тест (`make test`), **13** acceptance (`make acceptance`), `alembic head` → **`f3b4c5d6e7f8`**. Post-MVP A–F: [`plan-post-mvp-volny.md`](plan-post-mvp-volny.md). Сессия TZ-gap: [`plan-backend-do-tz.md`](plan-backend-do-tz.md).

**Проверка post-MVP (координатор, после пакета A):**

```text
billing + allowlist unit tests           → 11 passed
make lint                                → OK
make acceptance                          → 13 passed
```

## Статус волн

**Все четыре волны MVP (2026-12-11) — закрыты.**

| Агент | Статус |
|--------|--------|
| [MVP handoff приёмка](34315535-e4b2-43d7-8e80-ea9f6e8b579b) | **готово** — [`mvp-handoff-checklist.md`](mvp-handoff-checklist.md), `make acceptance`, Postman `openapi-skeleton` |
| [MVP blockers ТЗ](86446360-7c43-45e4-9ad4-08a61a9b45c0) | **готово** — 404 витрина модулей, TTL публичного аудита, блокировка лимита org, cockpit ← события; 211 тестов; миграция `f1a2b3c4d5e6` |
| [M04 MVP этап 2](1fadfe53-9103-439f-8912-500ad92664ab) | **готово** — `document_pack.section_word`, разделы ZIP как docx через `render_document`; `test_document_pack_zip.py` |
| [MVP exports admin](073abbcb-d682-47fb-a4fd-c8ccce0140c4) | **готово** — М13/М16/М17 word+excel, `GET /admin/audit-log`, `is_operator` read-only GET; миграция `f3b4c5d6e7f8` |

### MVP backend — итог для заказчика

| Критерий | Статус |
|----------|--------|
| Контракт API для интеграции фронта (скелет §4–§11, ключевые сценарии) | **да**, оценка **~72%** — [`mvp-handoff-checklist.md`](mvp-handoff-checklist.md) |
| Четыре волны агентов (blockers + M04 этап 2 + admin exports) | **закрыты** |
| Регрессия `make test` + §11 `make acceptance` | **зелёная** (211 + 13) |
| Полное ТЗ §7.1 (все модули, все Word/Excel, приложения А–Г с диска) | **нет** — см. раздел ниже |

**Вывод:** **MVP backend — да** для передачи UI-команде и smoke-онбординга (register → trial → org → модули → mock-оплата → файлы/jobs). Это не «всё ТЗ до конца»: нормативный корпус, prod-оплата, глубина модулей и React §7.1 — отдельные эпики.

## Что НЕ входит в MVP

Ниже — осознанно **вне** объёма четырёх волн и ~72% API; ориентиры: [`handoff-frontend.md`](handoff-frontend.md) (Gaps), [`audit-dorabotki.md`](audit-dorabotki.md), [`plan-m04-polnyj-sostav.md`](plan-m04-polnyj-sostav.md).

### Данные и документы

- Полный **нормативный корпус приложений А/Г** с диска заказчика (не seed + `backend/templates/app_b/`).
- **Диаграммы** и финальный макет Word **приложения Б** (R-008: заглушки в отчёте М01).
- **М04 этап 3+**: сотни Word по приложению Б, склонение ФИО, golden ZIP по хешам, `PackSchemaVersion` — после этапа 2 MVP ([`plan-m04-polnyj-sostav.md`](plan-m04-polnyj-sostav.md)).
- Полные **макеты §7.1 Word/Excel** по всем М02–М21 (MVP: registry/minimal context для М08, М11–М17, заглушки М18–М21).

### Клиент и продукт

- **React фронт §7.1** (FSD, оболочка модулей) — [`docs/frontend/01-obolochka-i-komplektnost.md`](../frontend/01-obolochka-i-komplektnost.md).
- Полный **протокол приёмки §11** UI + 21 модуль — [`docs/product/12-priemka-produkta.md`](../product/12-priemka-produkta.md).
- Cookie consent API, персональные цены спецтарифа, доплата при upgrade (У-2).

### Prod, инфраструктура, архитектура

- **ЮKassa prod:** IP allowlist, **`SELECT … FOR UPDATE`** на webhook (R-016; HMAC + `get_payment` уже есть).
- **Rabbit-консьюмеры пульта** и фоновые воркеры вне API-процесса (cockpit сейчас in-process + snapshot).
- **R-014:** split `domains/ot` на домены по модулям (задел `domains/audit`, ORM в presentation).
- **AG-22:** выравнивание ORM FK с Alembic для `user_id` подписки/платежа (миграция org — R-018 закрыта для Alembic).
- Celery beat для `expired`, журнал доступа к файлам, signed URL (R-011 частично).

### Глубина модулей (P1+ из [`plan-zapusk-agentov-ustaneniye.md`](plan-zapusk-agentov-ustaneniye.md))

- М02–М03: нарушения, предписания, связь с М01; инструкции из рисков.
- М05–М07: журналы/протоколы, ячейки табеля, импорт 1С не как пустая заглушка.
- М08–М09: факторы, календарь прививок.
- М10: `PATCH /admin/risk-levels`.
- М11: полные парсеры .sout/817н.
- М12–М14: нормы СИЗ, вложения инцидентов, `WorkPermitValidationService` на полных данных.
- М15: radar, feed, Word сводки, просрочки из М02/М07 в tasks.
- М16–М21: `PlanCollector`, расчёт СФР, банк вопросов, реальный LLM, паспорта оборудования.
- **AG-12:** полный CRUD работников/подразделений, импорт Excel по схеме приложения Г.
- **AG-08/10:** Redis-captcha, письма оператору, спеццены.
- Заголовок **`X-Organization-Id`** (контракт не реализован; active org + path).

### Открытые пункты реестра R-* (не блокируют MVP handoff)

| ID | Суть |
|----|------|
| R-008 | Word М01: диаграммы/полный макет |
| R-009 | Admin: полный CRUD справочников §10 (мероприятия СФР — только create+patch; удаление чек-листа — **да**) |
| R-014 | Архитектурный split |
| R-016 | Webhook гонка без `FOR UPDATE` |
| R-017 | Postman e2e, не все кейсы `34-priemka-backend.md` |

## Очередь агентов (после MVP)

Приоритеты из [`plan-zapusk-agentov-ustaneniye.md`](plan-zapusk-agentov-ustaneniye.md): **P2** (AG-20 оператор шире текущего `is_operator`), затем **P1** по экранам фронта. Параллельно **prod billing** (AG-02 остаток) — только перед live-оплатой.

### Пакет A — Prod billing (AG-02 остаток)

**Цель:** один переход платежа в `succeeded`, без двойного `subscription.activated`.

**Файлы:** `domains/ot/infrastructure/persistence/billing.py`, `integraciya-yookassa.md`, тест параллельных webhook.

**Prompt для агента:**

> Ветка `dev`, `backend/`. Добавь блокировку строки платежа `FOR UPDATE` в обработчике webhook ЮKassa; тест: два succeeded подряд → один период, одно событие. IP allowlist — опционально по `integraciya-yookassa.md`. Не трогай trial-gate (AG-01 закрыт). `make test`, обнови R-016 в `audit-dorabotki.md`. Без коммита.

### Пакет B — Работники и импорты (AG-12 + AG-21 остаток)

**Цель:** карточки работника/подразделения; `POST /orgs/{org_id}/imports/{type}` с 404 на неизвестный type.

**Prompt:**

> Реализуй CRUD employees/departments в рамках org (изоляция owner). Импорт: контракт job для типов из `32-spravochniki-formy-import-prilozheniya.md`; неизвестный `type` → 404; без схемы — 400, не 200 с пустым разбором. Тесты изоляции org. Минимальный diff, `make test`.

### Пакет C — М04 этап 3 (после [`plan-m04-polnyj-sostav.md`](plan-m04-polnyj-sostav.md))

**Цель:** рендер разделов из `document_templates` + контекст org/анкета; golden ZIP (список путей).

**Prompt:**

> Расширь `zip_builder` / `document_pack`: для deliverables M04 с непустым `storage_key` — рендер через реестр как sync `documents.render`. Golden-тест: фикстурная org, assert список путей в ZIP. Не хардкодить сотни файлов — только `module_deliverables` + шаблоны БД.

### Пакет D — Пульт М15 (AG-18 остаток)

**Цель:** `GET …/radar`, `…/feed`; tasks с просрочками из уже существующих данных М02/М05/М07.

**Prompt:**

> В `cockpit_read_model` добавь radar/feed; tasks помечай `нет данных`, если источник не реализован — не ноль. Тесты 403 чужой org, gate M15. Rabbit воркер не подключать — только API read-model.

### Пакет E — Приёмка и схема (AG-22)

**Цель:** FK user в ORM = миграции; handoff без противоречий OpenAPI; цены витрины vs `07-tarify-i-oplata.md`.

**Prompt:**

> Проставь FK `user_id` в ORM (RESTRICT/SET NULL по таблице, комментарий в alembic). Прогони `alembic upgrade head` на чистой БД. Сверь `handoff-frontend.md` с фактом. `export_openapi.py`. `make test`.

### Пакет F — Нормативный импорт (заказчик)

**Цель:** пайплайн загрузки приложения Г с диска в `document_templates` / редакции.

**Вне репозитория до файлов заказчика** — только описать контракт admin import в `32-*.md`, без выдуманных констант (У-3).

---

## После MVP (краткий указатель)

См. также: [`plan-zapusk-agentov-ustaneniye.md`](plan-zapusk-agentov-ustaneniye.md), [`handoff-frontend.md`](handoff-frontend.md), [`audit-dorabotki.md`](audit-dorabotki.md), [`mvp-handoff-checklist.md`](mvp-handoff-checklist.md).

Postman (после смены API):

```bash
cd backend && poetry run python scripts/export_openapi.py
poetry run python scripts/export_postman_from_openapi.py
```

## Доработки координатора в сессии 2026-12-11

Код backend **не менялся**: незакрытых дыр уровня MVP (битые тесты, отсутствующие эндпоинты волн 1–4, явные TODO по skeleton) не обнаружено. Обновлён только этот документ (секции «Что НЕ входит в MVP» и «Очередь агентов»).