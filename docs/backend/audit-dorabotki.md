# Аудит backend и реестр доработок

**Ветка:** `dev`. **Код:** `working-security/backend/`.  
**Сверка с:** `00-shablon-i-integraciya.md`, `01-obzor-i-granicy-backend.md`, `04-organizacii-i-kabinet.md`, `05-billing-tarify-podpiska.md`, `07-modul-m01-audit.md`, `32-spravochniki-formy-import-prilozheniya.md`, `33-generaciya-dokumentov-i-fayly.md`.

**Дата аудита:** 2025-12-11.

## Краткий вывод

Скелет платформы (миграция `75d970ff23dc`, витрина, биллинг-заглушка, CRUD М01–М21, зависимости org/module) совпадает с ранней фазой из `01` и журнала. Домен `domains/ot` сосредоточен в ORM `infrastructure/models.py`; application — только `ModuleAccessService`. Presentation работает напрямую с SQLAlchemy, без use-case и портов (кроме эталона `users`). М01: пункты проверки, sync, фото, Word с контекстом штрафов/пунктов; синхронная и асинхронная генерация пишут в `files` + storage; polling — `GET …/jobs/{task_id}` (R-012). М04: анкета (пробелы по обязательным полям), расширенные deliverables, ZIP с разделами §7 (заглушки) + опциональный титул Word; план — `plan-m04-polnyj-sostav.md`.

## Оценка по зонам

| Зона | Состояние | Комментарий |
|------|-----------|-------------|
| `domains/ot/infrastructure/models.py` | частично | Платформа + JSONB-заглушки; есть `document_templates`, `module_deliverables`; нет `audit_item_results`, FK org↔user |
| `domains/ot/application` | минимум | Только доступ к модулям; SQLAlchemy в application (контракт import-linter для `ot` не задан) |
| `presentation/v1` | прототип | Роутеры с `select`/`commit`; org/module gates на большинстве org-ручек |
| `infrastructure/document_generation` | частично | Реестр + docx/xlsx/zip, `storage_key`→файл, Celery→`files`; golden-снимок текста DOCX М01 |
| `alembic` | baseline | Две ревизии; env импортирует `ot` models |
| Тесты API | узко | `test_public_billing`; нет изоляции аудита/модулей |

## Реестр доработок

Приоритет: **P0** — безопасность/изоляция; **P1** — контракт ТЗ и М01; **P2** — документы и файлы; **P3** — архитектура и приёмка §7.1.

| ID | P | Область | Проблема / разрыв с ТЗ | Рекомендация | Ссылки |
|----|---|---------|------------------------|--------------|--------|
| R-001 | P0 | М01 / API | `POST …/documents/word` и `share` не проверяли привязку `audit_id` к `org_id` (чужой id в path) | Фильтр по `organization_id` в запросе (исправлено в коде) | `presentation/v1/audit/routers.py`, `07` |
| R-002 | P0 | М01 / публичное API | ~~утечка сырого `payload`, нет TTL~~ | **Закрыто:** 404 (нет/истёк токен, нет проверки); share пишет `expires_at`; ответ — белый список полей | `public_share.py`, `test_p0_security.py`, `test_audit_m01.py` |
| R-003 | P0 | Org | ~~`POST /organizations` без проверки лимита~~ | **Закрыто:** `OrganizationPolicy.ensure_can_create` → 403; trial без подписки — 1 org | `organizations.py`, `04`, `05`, `test_p0_security.py` |
| R-004 | P0 | Модули CRUD | ~~Списки только по `org_id`~~ | **Закрыто:** фильтр `organization_id` + `owner_user_id`; `GET …/{item_id}` в `generated_routers.py` (scaffold) | `generated_routers.py`, `audit/routers.py`, `test_p0_security.py`, `test_audit_m01.py` |
| R-005 | P1 | М01 / БД | ~~Нет `AuditItemResult`…~~ | **Сделано:** модели + миграция `b8c4e1a92f03` | `07`, `models.py` |
| R-006 | P1 | М01 | ~~Нет offline sync…~~ | **Сделано:** `domains/audit/domain/policies.py`, `application/offline_sync.py` | `07` |
| R-007 | P1 | М01 | ~~Нет загрузки фото…~~ | **Сделано:** `POST …/photos`, задача `files.compress_image` (stub) | `07`, `33` |
| R-008 | P1 | М01 / Word | Отчёт без штрафов/пунктов в контексте | **Частично:** секции приложения Б (титул, оглавление-заглушка, ОС, пункты, штрафы, план, диаграммы-заглушка); файл `backend/templates/app_b/M01_audit_report.docx` + `storage_key` в БД; полный макет Word/диаграммы — P2 | `07`, `shablony-dokumentov-integraciya.md` |
| R-009 | P1 | Admin | Чек-лист admin + журнал | **Частично (2026-12-20):** GET/PATCH/POST/**DELETE** `/admin/audit-checklist`, import JSON/CSV, UI create/import/DELETE, `GET /admin/audit-log`, `DELETE /admin/sfr/activities/{id}`, `audit_log` на мутациях (чек-лист, leads, activate, risk, SFR create/patch/delete, demo-pack). UI `/admin/reference-imports`. Нормативный корпус не добавлялся | `07`, `32`, `31` |
| R-010 | P2 | Документы | ~~Нет таблиц `document_templates`, `module_deliverables`~~ | **Сделано:** миграция `b8c4e1f92a10`, ORM | `32`, `33` |
| R-011 | P2 | Документы | ~~Нет `FileAccessService` / запись в `files`~~ | **Сделано:** `save_rendered_document`, `POST …/audits/…/documents/word`, `GET …/files/{id}` | `33`, `shablony-dokumentov-integraciya.md` |
| R-012 | P2 | Документы | ~~Нет xlsx/zip/Celery~~ | **Закрыто (async):** `documents.render` → `FileAccessService` + `file_id`; `GET /orgs/{org_id}/jobs/{task_id}`; М04 generate через тот же контракт | `33`, `10` |
| R-013 | P2 | Редакции | ~~Нет `source_uri`, unique (code, version)~~ | **Сделано:** модель + сид `REFERENCE_EDITIONS` | `32` |
| R-014 | P3 | Архитектура | Весь продукт в `domains/ot` + presentation→ORM | **Задел:** `api/domains/audit/README.md`; split — позже | `00`, `01` |
| R-015 | P3 | import-linter | Контракты только для `users`; `ot.application` тянет SQLAlchemy | **Закрыто (задел):** persistence + контракт `domains.ot.application` | `00` |
| R-016 | P3 | Billing | webhook ЮKassa, prod checkout | **Закрыто (prod-готовность):** trial-gate при `pending_activation`; mock complete — владелец; идемпотентность `FOR UPDATE` + `already_completed`; `upgrade` при `active`; **HMAC** + **GET payment** (`webhook_verify.py`, `webhook_payment_confirm.py`); опциональный **IP allowlist** (`YOOKASSA_WEBHOOK_IP_ALLOWLIST_ENABLED`, `webhook_ip_allowlist.py`); док — `integraciya-yookassa.md`, handoff | `05`, `integraciya-yookassa.md`, AG-02 |
| R-017 | P3 | Тесты | Нет API: trial 14 дней, M18–M21 gate, audit 403, golden docx | **Расширено:** §11 smoke; **golden:** `test_golden_audit_docx.py` (текст+размер); полный Postman e2e — **нет** | `05`, `07`, `33`, `34` |
| R-018 | P3 | Миграции | Нет FK `organizations.owner_user_id` → users; модульные таблицы без FK на org | **Закрыто:** `c8f91e2a4b7d` RESTRICT/CASCADE/SET NULL | `04` |

## Уже сделано в рамках аудита (код)

- Реестр рендереров `TemplateRegistry`, коды `builtin.simple_docx`, `audit.report_word` — см. `shablony-dokumentov-integraciya.md`.
- Фильтр `audit_id` + `org_id` на генерации Word (R-001); 404 при отсутствии проверки (word/share).
- P0: тесты `tests/api/test_p0_security.py`; `FileAccessService` в persistence; оплата — `BillingApplication` + `common/ports/payments`.
- Handoff для UI: **`docs/backend/handoff-frontend.md`**.
- P3 (2025-12-11): billing mock + тесты приёмки; FK миграция; `ModuleAccessService` в `infrastructure/persistence`; README слайса audit.
- **Надёжность платформы (2025-12-11):** `ModuleAccessService` — `pending_activation` не идёт в `_tariff_allows` по коду `trial`; расширенные модули только при `status=active`; `subscription/me` + валидация `select-module`; mock complete с `user_id`; R-013 без новой миграции (`b8c4e1f92a10`).
- P2 R-010–R-013: миграция `b8c4e1f92a10`, ORM `DocumentTemplateModel` / `ModuleDeliverableModel`, сид `seed_catalog.py`; bootstrap MIME из БД — `bootstrap_db_templates.py`; R-011 Word→`files`; R-012 Celery persist + jobs API + М04 zip (2025-12-11).
- P0 (поток агентов): R-002–R-004 — публичный audit 404, лимит org при создании, изоляция CRUD по `owner_user_id`; тесты `tests/api/test_p0_security.py`; план — `plan-rabot-agentov.md`.
- **P1 М01 (2025-12-11):** R-005–R-009 — `b8c4e1a92f03`, `domains/audit`, offline sync (политика без `updated_at` → server_kept), CRUD пунктов проверки, фото (лимит/MIME), Word через `audit.report_word`, admin import чек-листа, `GET /audit/{id}`; тесты `tests/api/test_audit_m01.py`, `tests/unit/domains/audit/`.
- **AG-03/AG-10/AG-11 (2026-12-11):** истечение `period_end` → `expired` (`subscription_expiry.py`); privacy `data_subject_requests` + `mailing_opt_in`; captcha заявок (`CAPTCHA_ENABLED`); `audit_log` + миграция `d4e2f8a1b3c0`; тесты `test_ag03_privacy_leads_audit.py`.
- **М09–М12 (2025-12-11):** доменные правила (прививки, шкала риска §10.1, XML ФГИС без автоотправки, СИЗ из рисков); миграция `c3d4e5f6a7b8`; `GET/PATCH /admin/risk-levels`; разрыв плана AG-16/AG-17 по календарю/нарядам/вложениям — частично закрыт (без Word/Excel пакетов и полного парсера импорта СОУТ).
- **М13–М17 (2025-12-11):** application-слои + роутеры (`incidents`, `work_permits`, `ot_plan`, `sfr`); этапы НС, state machine нарядов, годовой план/collect/budget, кейсы СФР + admin `sfr_activities`; миграция **`b8d4e1f2a3c6`**; тесты `tests/api/test_m13_m17_modules.py`.
- **М13/М16/М17 Word+Excel (2026-12-11):** минимальный контекст → `files` через registry; админ `GET /admin/audit-log`, роль оператора `is_operator`; миграция **`f3b4c5d6e7f8`**.
- **§8 (2026-12-11):** табель → блок обучения; `domain_publisher` + `EVENTS_ENABLED`; импорт работников job; миграция **`d1e2f3a4b5c6`**; `test_cross_module_flows.py`, `test_employee_import_m05.py`.
- **Шаблоны приложения Б (2025-12-11):** `backend/templates/app_b/*.docx`, идемпотентный сид `document_templates`, рендер по `storage_key`, секции М01; `test_docx_storage_renderer.py`, `test_golden_audit_docx.py`.
- **Приложение А чек-лист (2026-12-11):** FK `audit_checklist_items.edition_id` → `reference_editions`; admin import JSON/CSV (`checklist_bulk.py`, `importers/audit_checklist.py`); миграция `e2f3a4b5c6d7`; тесты `test_admin_audit_checklist_import.py`, `test_audit_checklist_import.py` (unit).
- **R-009 / М14 docs (2026-12-11):** `DELETE /admin/audit-checklist/{id}` + `admin.audit_checklist.delete` в `audit_log`; `PATCH /admin/sfr/activities/{id}`; М14 `POST …/work_permits/{id}/documents/word|excel` (`work_permits.permit_*`); тесты `test_ag03_privacy_leads_audit.py`, `test_m13_m17_document_exports.py` (+3).
- **Волна H (2026-12-11):** М08/М11/М12 `POST …/{id}/documents/word|excel` — краткая выгрузка (`medical.campaign_*`, `sout.workplace_*`, `ppe.issue_*`), не макет приложения Б.
- **М04 этап 1 (2025-12-11):** расширен сид `MODULE_DELIVERABLES`, карта путей ZIP, пробелы по `QUESTIONNAIRE_REQUIRED_FIELDS`, `include_readme_docx`; `plan-m04-polnyj-sostav.md`; тесты `test_document_pack_zip.py` (+7).

## Рекомендуемый порядок работ

1. ~~P0: R-002–R-004~~ (закрыто 2025-12-11).
2. ~~P1: R-005–R-009~~ (2025-12-11; R-008 — полный макет приложения Б отложен).
3. P2: ~~R-010–R-012~~ (2025-12-11); шаблоны `backend/templates/`; **М04 этап 1** (2025-12-11): deliverables+пути, `test_document_pack_zip.py`; далее — Word по разделам, golden zip полный.
4. P3: R-014–R-018 (слои, линтер, тесты приёмки).

## Связанные документы

- `docs/backend/shablony-dokumentov-integraciya.md` — подключение шаблонов.
- `docs/backend/zhurnal-realizacii.md` — статус этапов.
- `docs/backend/34-priemka-backend.md` — критерии приёмки (при закрытии пунктов реестра).