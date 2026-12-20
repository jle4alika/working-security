# Критерии приёмки backend

**ТЗ:** §11, частично §10.3.

## Готово к фронту (handoff, ветка `dev`, 2025-12-11)

Контракт для UI: **`docs/backend/handoff-frontend.md`**. OpenAPI: `backend/docs/openapi.json`.

| Критерий | Статус |
|----------|--------|
| `make lint` (black + import-linter) | да |
| `make test` | 200 passed |
| `scripts/run_acceptance_smoke.sh` | subset §11 (`pytest -m acceptance`) |
| Auth JWT + cookie, register (профиль, согласия) | частично (`03`) |
| Публичный биллинг, trial 14 дней, выбор модуля | да |
| Организации + active org + лимит + GET/PATCH `/{id}` | частично |
| Изоляция org / owner (`403`) | да, тесты P0 |
| Gates модулей M01–M21, M18–M21 на тарифе | да (unit + зависимости) |
| Скелет CRUD всех модулей в OpenAPI | да |
| М01: sync, share, public report, word→file | частично (без полного §7 ТЗ) |
| CORS для dev | да (`CORS_ORIGINS` в `api/app.py`) |
| Captcha/согласия регистрации | частично (`test_m18_m21_platform`, `test_password_policy`) |
| Полные сценарии §11 / Postman per domain | **частично** (`test_acceptance_section11.py`, маркер `acceptance`; скелет `docs/postman-collection.json`, v3 `backend/postman/collections/working-security-api/`) |

Дальше по реестру: `audit-dorabotki.md` P1–P3.

## Публичная часть и подписка (API)

| Проверка | Ожидание | Автотест |
|----------|----------|----------|
| GET billing | 5 тарифов, цены месяц/год, 21 модуль, группы | `tests/api/test_public_billing.py` |
| Trial | 14 дней, выбор 1 функции + М05 + М15; checkout не режет trial до `activate-pending` | `test_acceptance_section11.py`, `test_trial_billing.py` (`acceptance`), `test_module_access.py`, `test_subscription_access.py` |
| Оплата тест | webhook/mock идемпотентны; prod webhook с HMAC при `YOOKASSA_SHOP_ID`; pending → activate-pending | `test_acceptance_section11.py`, `test_trial_billing.py`, `test_billing_application.py`, `test_webhook_verify.py` |
| Лимиты org | 5/10/20/50/unlim | вручную / сидер `seed_catalog` |
| Расширенные | М18–М21 только на старших | `tests/unit/domains/ot/test_module_access.py` |
| Expired | API модулей закрыт, GET files своих — по политике | `test_acceptance_section11.py` (`acceptance`), `test_ag03_privacy_leads_audit.py` |
| Org isolation | Чужая org / owner → 403 | `test_acceptance_section11.py` (косвенно expired), `test_p0_security.py` (`acceptance`) |
| Регистрация/заявка | captcha, согласия | заявки connection/special-tariff — `test_ag03`, `test_m18_m21_platform`; регистрация — без полного e2e с БД |

## Модули М01–М21

На каждый модуль — таблица сценариев из соответствующего `NN-modul-*.md`:

- код модуля, входные данные, HTTP действие, ожидаемый JSON/файл.

| Сценарий | Автотест |
|----------|----------|
| М01 sync без подписки → 403 | `tests/api/test_module_forbidden.py` |
| Остальные CRUD / изоляция org | не покрыто (R-004, generated_routers) |

## Межмодульные §11

- Офлайн аудит + sync.
- Массовые импорты.
- Табель vs обучение в день неявки.
- Публичные ссылки и QR.
- Изоляция по direct URL.

### Smoke §11 (автоматизация)

| Сценарий | Маркер / файл |
|----------|----------------|
| Trial 14 дней | `acceptance` → `test_trial_start_*`, `test_acceptance_trial_start_fourteen_days` |
| Pending checkout, trial_active | `test_acceptance_pending_activation_keeps_trial_active` |
| Истечение периода → 403 модуль | `test_acceptance_expired_subscription_blocks_module` |
| Изоляция org (чужой owner) | `acceptance` → `test_foreign_org_module_list_returns_403` |
| Идемпотентность mock / webhook | `acceptance` → `test_mock_webhook_idempotent`, `test_complete_mock_payment_idempotent` |
| Prod webhook: подпись | `test_acceptance_yookassa_webhook_rejects_bad_signature`, `test_acceptance_yookassa_webhook_accepts_signed_body` |
| Prod webhook: сверка API | `test_acceptance_yookassa_webhook_rejects_api_status_mismatch`, `test_webhook_payment_confirm.py` |
| Mock complete только владельцу | `acceptance` → `test_complete_mock_payment_rejects_other_user` |
| Admin DELETE пункта чек-листа | `acceptance` → `test_acceptance_admin_checklist_delete` |
| Reference-import неизвестный kind → 404 | `acceptance` → `test_acceptance_reference_import_unknown_kind_404` |
| Admin DELETE мероприятия СФР | `acceptance` → `test_acceptance_admin_sfr_activity_delete` |

Запуск: `cd backend && make acceptance` (или `./scripts/run_acceptance_smoke.sh`). Handoff: [`mvp-handoff-checklist.md`](./mvp-handoff-checklist.md).

## Документы

| Проверка | Автотест |
|----------|----------|
| Минимальный docx (ZIP-сигнатура, рендер audit.report_word) | `tests/unit/infrastructure/test_document_renderer.py` |
| Golden-снимок текста DOCX М01 (размер + SHA256 абзацев) | `tests/unit/infrastructure/test_golden_audit_docx.py` |
| Рендер по `document_templates.storage_key` | `tests/unit/infrastructure/test_docx_storage_renderer.py` |

## Нефункциональные

- `make lint`, `make test` в CI.
- Health `/health`, метрики Prometheus — `tests/api/test_profile.py` (health).
- Миграции с нуля до head на чистой БД — ревизия **`b2c3d4e5f6a7`** (публичные M18–M21, leads, exam_attempts).

## Протокол

Автотесты API (pytest) + `pytest -m acceptance` + ручной чеклист Postman collection per domain (Postman — по мере появления коллекции в репозитории).

Визуальное совпадение UI — приложение Д, не backend.