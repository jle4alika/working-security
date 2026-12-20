# План доведения backend до ТЗ

**Ветка:** `dev`. **Alembic head:** `c4d5e6f7a8b0` (`reference_import_jobs`).  
**Оценка:** контракт API для фронта **~72–74%**; полное ТЗ (§7.1, приложения А–Г с диска, React) **~35–40%**.

## Baseline (фаза 1, 2026-12-11)

| Проверка | Результат |
|----------|-----------|
| `make test` | **241 passed** |
| `make acceptance` | **13 passed** |
| `make lint` | black + import-linter OK |
| `alembic heads` | `c4d5e6f7a8b0` |

Grep TODO/stub в `presentation`/`domains` (сводка): cockpit read-model stub (M15 summary/tasks — не заглушка HTTP), СОУТ `use_stub_file`, captcha/LLM stub, Celery `compress_image`, парсеры 1С/ЗУП stub, `integrations/stubs.py`.

## Сделано в этой сессии

| Пакет | ТЗ / R | Изменения |
|-------|--------|-----------|
| **R-009 admin** | `31`, `32`, R-009 | `DELETE /admin/audit-checklist/{item_id}` + `audit_log`; `PATCH /admin/sfr/activities/{id}` |
| **М14 документы** | `20`, §7.1 (минимальный контекст) | `POST …/work_permits/{id}/documents/word|excel` → registry `work_permits.permit_word` / `permit_xlsx` |
| **Документация** | handoff, реестр | `handoff-frontend.md`, `audit-dorabotki.md`, `mvp-ostatok-posle-volny.md` |

Тесты: +3 (`test_admin_delete_checklist_writes_audit`, `test_work_permit_document_export` ×2, unit xlsx registry).

## Сводная таблица разрывов (аудит)

Приоритет: **P0** безопасность/оплата; **P1** экраны MVP; **P2** документы/импорт; **P3** архитектура/приёмка.

| Пункт | Статус | P | Комментарий |
|-------|--------|---|-------------|
| AG-01 trial + checkout | **готово** | P0 | Trial и выбор модуля: `SELECT … FOR UPDATE`; `test_trial_billing.py` |
| AG-02 webhook гонка / FOR UPDATE | **готово (код)** | P0 | `FOR UPDATE` + HMAC + `get_payment`; боевые ключи магазина — env |
| AG-04 М01 глубина (фото лимит, sync policy) | частично | P1 | Чек-лист специалиста **да**; сжатие фото stub |
| AG-05 async jobs | частично | P1 | Контракт есть; edge без брокера |
| AG-07 PATCH/DELETE модулей | частично | P1 | Много PATCH в роутерах; generated scaffold без DELETE |
| AG-08 captcha Redis | частично | P1 | stub token |
| AG-10 leads email / спеццена | частично | P1 | PATCH статус **да** |
| AG-12 работники | **готово** | P1 | CRUD и импорт: повтор строки обновляет работника (`created_count` / `updated_count`, статус `completed`) |
| R-008 Word М01 макет Б | частично | P2 | Секции + шаблон; диаграммы нет |
| R-009 admin | **частично** | P1 | DELETE чек-листа + audit на мутациях |
| М04 этап 3+ | нет | P2 | Сотни docx, golden ZIP |
| М06–М12 Word/Excel | частично | P2 | М06/М08–М12: POST documents word/excel (краткая выгрузка). Полные макеты приложения Б — нет файлов |
| М18–М21 Word | нет | P2 | Только публичные токены/QR |
| `X-Organization-Id` | **нет (документировано)** | P3 | `handoff-frontend.md`, `04-organizacii` |
| Импорт приложения Г | нет | P2 | Без файлов заказчика |
| R-014 split domains/ot | нет | P3 | Задел `domains/audit` |
| AG-22 ORM FK user_id | нет | P3 | Alembic org FK закрыт |
| Приёмка §11 UI | нет | P3 | Frontend |

## Очередь волн (следующие агенты)

### Волна G — оплата и P0

**Prompt:** «Ветка dev. Закрой AG-01 и остаток AG-02: trial при `pending_activation` до `activate-pending`; `SELECT … FOR UPDATE` на платеже; тест гонки webhook. Файлы: `billing.py`, `module_access.py`, `test_trial_billing.py`, `integraciya-yookassa.md`. Без коммита; `make test` + `make acceptance`.»

### Волна H — документы модулей без POST

**Сделано (2026-12-11).** `medical.campaign_*`, `sout.workplace_*`, `ppe.issue_*`; `POST …/{id}/documents/word|excel` → `files`. Тесты `test_m08_m12_document_exports.py`. Полный макет приложения Б не входил в волну.

**М09/М10 (2026-12-20).** `vaccination.event_*`, `risk_assessment.card_*`; тесты `test_m09_m10_document_exports.py`.

**М06 (2026-12-20).** `curricula.program_*`, `curricula.internship_*`; тесты `test_m06_document_exports.py`.

### Волна I — admin и импорт

**Prompt:** «AG-20/AG-21: оператор vs superuser на PATCH leads; `DELETE`/`deactivate` для `sfr/activities`; неизвестный `imports/{type}` → 404; парсер СОУТ без строки → 400 (не пустой успех). Файлы: `admin/routers.py`, `sout/routers.py`, `imports/registry.py`, `test_*`.»

### Волна J — глубина §8

**Prompt:** «AG-15/AG-17: импорт табеля 1С не возвращает успех из `integrations/stubs.py`; наряд `issue` с полной валидацией при наличии данных М05/М08/М12; Celery для длинного импорта работников (опционально).»

## Артефакты для координатора

- Реестр: `docs/backend/audit-dorabotki.md`
- Handoff: `docs/backend/handoff-frontend.md`, `mvp-handoff-checklist.md`
- Агенты: `docs/backend/plan-zapusk-agentov-ustaneniye.md`
- OpenAPI: после смены ручек — `poetry run python scripts/export_openapi.py`