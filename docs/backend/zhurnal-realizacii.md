# Журнал реализации backend

Ветка: `dev`. Шаблон: `working-security/backend/`.

## Статусы этапов

| Этап | Описание | Статус | ~% handoff |
|------|----------|--------|------------|
| 0 | Копия шаблона, журналы, baseline | миграции + FK org | **85%** |
| 1 | Файлы, редакции, Celery | `FileAccessService`, word→file_id, Celery optional | **45%** |
| 2–10 | Платформа §4–§6, работники | register+consents, org+реквизиты, legal/forms catalog, leads, billing | **82%** |
| 11–31 | М01–М21 | М01–М17 углублены; М18–М21 — публичные/3D задел | **72%** |
| 32–33 | OpenAPI, локальная проверка | `openapi.json`, lint, 211 тестов, **handoff-frontend.md** | **85%** |
| P3 | Приёмка §7.1, billing, FK, линтер | задел; полная §11 — нет | **50%** |

**Сводно для передачи фронту (контракты API по OpenAPI): ~72%.** Полная глубина §7.1 / приложения А–Г — нет. Детали — `docs/backend/handoff-frontend.md`.

## Аудит кода (2025-12-11)

- Проверены: `domains/ot`, `presentation/v1`, `infrastructure/document_generation`, миграции `a5e0f31d2cae`, `75d970ff23dc`.
- Итог: прототип платформы согласован с ранним этапом `01`; отклонения и приоритеты — **`docs/backend/audit-dorabotki.md`** (реестр R-001…R-018).
- Шаблоны документов: **`docs/backend/shablony-dokumentov-integraciya.md`**; в коде — `TemplateRegistry`, коды `builtin.simple_docx`, `audit.report_word`.
- Исправление по аудиту: фильтр `audit_id` + `org_id` на выдаче Word (R-001).
- **P1 М01 (2025-12-11):** R-005–R-009; чек-лист, пункты, план, фото, admin import; R-008 — секции приложения Б + файл-шаблон (см. AG-21 ниже); тесты `test_audit_m01.py`, `test_golden_audit_docx.py`.
- P3: FK `c8f91e2a4b7d`; **AG-02:** HMAC webhook при `YOOKASSA_SHOP_ID`; `integraciya-yookassa.md`; §11 smoke — `run_acceptance_smoke.sh`, `test_acceptance_section11.py`; golden docx / Postman e2e — нет.
- P2 (2025-12-11): `document_templates`, word→`files`, Celery `documents.render` + `GET …/jobs/{task_id}`; М04 generate ZIP; bootstrap `bootstrap_db_templates.py`.
- **P0 (2025-12-11):** R-002 публичный audit → 404; R-003 `OrganizationPolicy` / `create_organization`; R-004 фильтр `owner_user_id` в CRUD модулей и audit; тесты `backend/tests/api/test_p0_security.py`; план агентов `docs/backend/plan-rabot-agentov.md`.
- **Биллинг / доступ (AG-01, 2025-12-11):** `pending_activation` + `activate-pending`, mock complete с владельцем, `upgrade` только при `active`, `subscription/me` (`trial_active`, `period_end`), gates M18–M21; обновлены `handoff-frontend.md`, `34-priemka-backend.md`.
- **М02–М05 (2025-12-11):** предписания (нарушения, Word), инструкции (publish), employees/departments, `training-eligibility` + stub `TimesheetQueryPort`; миграция `e1b2c3d4e5f6`; тесты `test_prescriptions_m02.py`, `test_instructions_m03.py`, `test_employees_m05.py`.
- **М06–М08 (2025-12-11):** программы (approve, стажировки), табель (cells, grid, export-t13), медкампании (activate/close); `SqlAlchemyTimesheetQueryPort` для М05; миграции `f7a8b9c0d1e2` + merge **`a9e1f2b3c4d5`**; тесты `test_curricula_m06.py`, `test_timesheet_m07.py`, `test_medical_m08.py`.
- **М09–М12 (2025-12-11):** прививки (календарь, bulk, просрочка), риски (произведение×уровень, admin пороги), СОУТ (импорт job, XML ФГИС), СИЗ (ЕТН, выдача из риска, просрочка замены); миграция **`c3d4e5f6a7b8`** (цепочка head **`b8d4e1f2a3c6`**); тесты `test_*_m09.py` … `test_*_m12.py`, `test_risk_scale.py`; обновлены `handoff-frontend.md`, OpenAPI.
- **AG-03 / AG-10 / AG-11 (2026-12-11):** `period_end` → `expired`; модули 403, **свои файлы** `GET …/files/{id}` без module-gate; `activate-pending` снова открывает модули; privacy/captcha/`audit_log`; миграции `d4e2f8a1b3c0`, merge `6cdd49df593a`; `test_ag03_privacy_leads_audit.py`.
- **M15 + CORS (2025-12-11):** `cockpit_read_model.py`, unique snapshot `f7c2a91e4b10`; `test_cockpit_m15.py`; `CORS_ORIGINS` в `app.py` (см. `.env.example`).
- **М13–М17 (2026-12-11):** этапы/вложения/аналитика происшествий; state machine нарядов + `validation-preview`; годовой план, `collect-from-sources`, бюджет 0,2% ТК; кейс СФР, переносы сумм, admin-справочник мероприятий; миграция **`b8d4e1f2a3c6`** (цепочка `a9e1f2b` → `c3d4e5f6a7b8` → `b2c3d4e5f6a7`); роутеры `incidents`, `work_permits`, `ot_plan`, `sfr`; тесты `test_m13_m17_modules.py`; OpenAPI обновлён.
- **M18–M21 + платформа (2026-12-11):** слои plant3d, публичные exams/courses/equipment QR; `POST /auth/register` с согласиями/captcha; `GET/PATCH /organizations/{id}`; leads special-tariff; admin PATCH статуса заявок; LLM-порт `infrastructure/llm/`; миграция `b2c3d4e5f6a7` → `b8d4e1f2a3c6`; тесты `test_m18_m21_platform.py`.
- **Шаблоны Б / AG-21 (2025-12-11):** `storage_key` + `docx_template_file`, плейсхолдеры `backend/templates/app_b/`, секции `audit.report_word`, golden `test_golden_audit_docx.py`.
- **М04 этап 1 (2026-12-11):** расширенный ZIP, сид deliverables, `include_readme_docx`, анкета — `plan-m04-polnyj-sostav.md`; `test_document_pack_zip.py` (7).
- **М04 этап 2 MVP (2026-12-11):** `document_pack.section_word`, `template_code` у разделов → docx в ZIP через общий `render_document`; сид/upsert; `test_document_pack_zip.py` (8); `plan-m04-polnyj-sostav.md`, `10-modul-m04`, handoff.
- **Excel / Т-13 (2026-12-11):** `timesheet.t13_xlsx`, `export-t13?save_file=true`; заглушки М02/М05 xlsx → `files`; `test_golden_t13_xlsx.py`.
- **Приложение А чек-лист (2026-12-11):** admin import JSON/CSV, FK `reference_editions`, `GET /admin/reference-editions`; миграция `e2f3a4b5c6d7`; head Alembic `e2f3a4b5c6d7`.
- **Приложения Г/Д + org (2026-12-11):** `GET /public/legal-documents`, `GET /public/document-forms`; реквизиты org + `details_schema`; `POST /admin/demo-pack/app-d/import`; сид `LEGAL_DOCUMENT_VERSIONS`; `test_org_catalog_appendix.py`.
- **MVP blockers (2026-12-11):** `GET /public/modules/{code}` → 404; публичный аудит (`expires_at`, урезанный ответ); `OrganizationPolicy` advisory lock + `FOR UPDATE`; пульт подписан на `incident.created` / `work_permit.issued`; миграция `f1a2b3c4d5e6`; тесты `test_public_share.py`, `test_cockpit_event_tasks.py`, доп. кейсы в `test_p0_security.py` / `test_org_catalog_appendix.py`.
- **М13–М17 экспорт + админ (2026-12-11):** registry `incidents.*`, `ot_plan.*`, `sfr.*`; POST word/excel в `files`; `GET /admin/audit-log`; `user_profiles.is_operator` + read-only GET; миграция **`f3b4c5d6e7f8`** (head); `test_m13_m17_document_exports.py`; handoff `31`, OpenAPI.
- **Сквозной слой §8 (2026-12-11):** `SqlAlchemyTimesheetQueryPort` блокирует `training-eligibility` по ячейкам М07; `infrastructure/events/` + `EVENTS_ENABLED` (Rabbit + in-process fallback); события `incident.created` / `work_permit.issued`; `POST/GET …/employees/import` (job `employee_import_jobs`, парсер `zup_employees` stub); миграция **`d1e2f3a4b5c6`**; тесты `test_cross_module_flows.py`, `test_employee_import_m05.py`, `test_domain_publisher.py`, `test_sql_timesheet_query.py`; план §8 — частично закрыт.
- **Интеграции / приёмка (2026-12-11):** AG-02 — сверка webhook ЮKassa с `get_payment` в prod (`webhook_payment_confirm.py`); CSV `zup_employees`, СОУТ import commit + stub `fixtures/sout_import_stub.csv`; Postman скелет (`docs/postman-collection.json`, `backend/postman/collections/working-security-api/`); §11 — кейс API mismatch в `test_acceptance_section11.py`.
- **AG-12 / пакет B (2026-12-11):** CRUD employees/departments (PATCH, архив, проверка `department_id` в org); фасад `domains/imports` + `POST/GET …/imports/{type}` / `…/imports/jobs/{id}` (`zup_employees`, `employees_excel`); схема `data/import_schemas/employees_excel.json`; без миграции (таблица `employee_import_jobs`); тесты `test_org_imports_ag12.py`, доп. `test_employees_m05.py`; `handoff-frontend.md`, `32-spravochniki-formy-import-prilozheniya.md`.
- **TZ-gap сессия (2026-12-11):** R-009 `DELETE` чек-листа + `PATCH` мероприятий СФР; М14 word/excel (`work_permits.permit_*`); **241** тест; план остатка — `plan-backend-do-tz.md`.
- **Волна H (2026-12-11):** М08/М11/М12 краткая выгрузка Word/Excel → `files`: `medical.campaign_*`, `sout.workplace_*`, `ppe.issue_*`; `POST …/{id}/documents/word|excel`; тесты `test_m08_m12_document_exports.py`. Полный макет приложения Б не делался.
- **M19 / M20 / импорт (2026-12-14):** демо-банк экзамена и `POST …/attempts/{id}/finish`; учебный чат `action=chat` (ключ модели или заглушка, черновики скрыты); импорт работников создаёт и обновляет строки, job `completed`; в сид каталога форм добавлены краткие выгрузки М08/М11/М12. `make test` — 270 passed. Alembic head по-прежнему `f3b4c5d6e7f8`.
- **М09 / М10 краткая выгрузка (2026-12-20):** `POST …/vaccination/{id}/documents/word|excel` и `POST …/risk_assessment/{id}/documents/word|excel` → `files`; registry `vaccination.event_*`, `risk_assessment.card_*`; сид шаблонов; тесты `test_m09_m10_document_exports.py`. Контракт офлайн sync М01 — `m01-offline-sync-kontrakt.md`. На пульте М15 кнопки Word/ссылки disabled: ручки `POST /cockpit/reports/summary-word` нет. `make test` — **274** passed.
- **UUID default на живой БД (2026-12-20):** поздние таблицы (`legal_document_versions`, `exam_attempts`, `course_dialog_states` и ещё 13) создавались без `gen_random_uuid()` / `TIMEZONE('utc', now())`; сид и публичные M19/M20 падали с `null id`. Миграция **`a1b2c3d4e5f9`** (одна голова); в `UUIDMixin` / timestamps добавлен Python `default`. Сид каталога проходит. Живой smoke `:8002`: billing, register→trial→M01, M19 finish 3/3, M20 chat, Word/Excel M09/M10. `make acceptance` — **13** passed.
- **Волна 2 админка + уведомления (2026-12-20):** UI чек-листа (создание, импорт JSON/CSV, DELETE); `DELETE /admin/sfr/activities/{id}` + `audit_log`; страница `/admin/reference-imports` (validate/apply/job, `committed_to_target: false`); письмо оператору на `POST /public/leads/*` через SMTP, при `SMTP_ENABLED=false` — лог. Acceptance: checklist DELETE, reference-import 404, SFR DELETE. Нормативка не добавлялась.
- **M15 Word + admin reference-imports (2026-12-20):** `POST /cockpit/reports/summary-word` → `files`, скачивание `GET /cockpit/files/{id}`; кнопка Word на вкладке «Отчёт». Каркас `POST /admin/reference-imports/{kind}/validate|apply` и `GET …/jobs/{id}`; неизвестный kind → 404; демо JSON для `appendix_g_employees` и `appendix_g_exam_questions` без файлов заказчика. Миграция **`c4d5e6f7a8b0`**. Пилот SQL-APP-LAYER: проверка org на `GET /cockpit/feed` вынесена в `cockpit_read_model`. Rabbit-консьюмеры пульта вне API не делались — TODO в `onion-sloi.md`. `make test` — **286** passed, `make acceptance` — **13**.
- **Волна 3: М06 выгрузки + SQL М09/М12 (2026-12-20):** краткие `POST …/curricula/{id}/documents/word|excel` и `…/internships/{id}/documents/word|excel` → `files`; registry `curricula.program_*` / `curricula.internship_*`; кнопки на экране М06. SQL убран из роутеров `vaccination` и `ppe` (`application/*` + `*_store`). `make test` — **308** passed, `make lint` OK. Alembic head без изменений: **`c4d5e6f7a8b0`**.
- **M15 публичная ссылка руководителю (2026-12-20):** `POST /cockpit/orgs/{org_id}/share` (TTL `PUBLIC_COCKPIT_SHARE_TTL_DAYS`), `GET /public/cockpit-reports/{token}` — снимок radar/feed без ФИО/`employee_id`/заголовков событий; чужая org → 403, истёкший токен → 404. Кнопка на вкладке «Отчёт», UI `/p/cockpit/:token`. Слои: `domain/cockpit`, `application/cockpit`, `cockpit_public_share`. Миграция не нужна (`public_share_tokens`). `make test` — **308** passed, `make acceptance` — **16**.
- **NORM-DEMO-PACK + SQL М08/М10 + DOCS М03/М18–М21 (2026-12-20):** каталог `data/normatives/` (40 пунктов чек-листа DEMO, ЕТН/опасности/СОУТ/работники/вопросы); `application/medical`, `application/risk_assessment` + stores; краткие Word/Excel М03 и М18–М21; REF-IMPORT `committed_to_target` для demo kind. OpenAPI/Postman обновлены. `make test` — **319**, `make acceptance` — **19**.

## Открытые вопросы У

| ID | Область | Решение |
|----|---------|---------|
| У-1 | Поля реквизитов организации | Расширяемые колонки + JSONB до приложения Д |
| У-2 | Доплата при смене тарифа | Не реализовано; только апгрейд лимита org |
| У-3 | Полный импорт приложений А–Г | Инфраструктура редакций + демо-сидеры |

## Решения

- Оплата: mock (`PAYMENT_MOCK_ENABLED=true`) или ЮKassa (`YOOKASSA_*`); webhook `POST /api/v1/billing/yookassa/webhook`; см. `integraciya-yookassa.md`.
- Событие `fastapi.subscription.activated` после `activate-pending` / прямой активации.
- Файлы: локальный каталог `FILE_STORAGE_PATH` в dev.