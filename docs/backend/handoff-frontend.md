# Handoff: backend → frontend

**Ветка:** `dev`. **Корень API:** `/api/v1`. **Спека:** `backend/docs/openapi.json` (экспорт `scripts/export_openapi.py`). **Интерактивно:** `/api/docs`, `/api/openapi.json`.

## Аутентификация

| Способ | Вход | Использование на клиенте |
|--------|------|---------------------------|
| JWT | `POST /api/v1/auth/jwt/login` | Заголовок `Authorization: Bearer <token>` на защищённых ручках |
| Cookie | `POST /api/v1/auth/cookie/login` | Cookie сессии fastapi-users (для same-site веба) |
| Регистрация | `POST /api/v1/auth/register` | ФИО, должность, `consents[]`, опционально ДР, `captcha_token` при `CAPTCHA_ENABLED`; пароль — не только цифры |

Дополнительно: `POST /api/v1/auth/forgot-password`, `GET/PATCH /api/v1/users/me` (шаблон), профиль кэша — `GET /api/v1/profile/me`.

## Контекст организации

| Механизм | Реализация сейчас |
|----------|-------------------|
| `X-Organization-Id` | **Не используется** на backend. Контекст задаётся **UUID в path**: `/api/v1/orgs/{org_id}/…` |
| Активная org в кабинете | `GET/POST /api/v1/organizations/active` — UI хранит выбор; при вызовах модулей подставляет `org_id` в URL |
| Проверка доступа | `require_org_access`: чужой `org_id` → **403** `{"detail":"Организация не найдена или недоступна"}` |

Рекомендация UI: после логина загрузить `GET /organizations`, выставить active, далее все модульные запросы — с выбранным `org_id`.

## Типовые ошибки

| Код | Когда | Тело |
|-----|--------|------|
| **403** | Чужая org, модуль не в подписке (`require_module`), лимит org, файл не ваш | `{"detail": "<текст на русском>"}` |
| **404** | Нет/истёк публичный отчёт аудита или снимок пульта, неизвестный код модуля витрины, нет сущности (share/word/файл) | то же |
| **400** | `AppError` (биллинг, trial, валидация бизнес-правил) | `{"detail": "…"}` |
| **401** | Нет/невалидный JWT/cookie | fastapi-users |
| **500** | Необработанное | общее сообщение (без стека) |

Проверка модуля: **403** «Модуль недоступен по текущей подписке».

## Онбординг (рекомендуемый порядок)

```mermaid
sequenceDiagram
    participant UI
    participant API
    UI->>API: POST /auth/register
    UI->>API: POST /auth/jwt/login
    UI->>API: POST /subscription/trial/start
    UI->>API: POST /subscription/trial/select-module (1 модуль + M05/M15 в trial)
    UI->>API: POST /organizations
    UI->>API: POST /organizations/active
    UI->>API: GET /orgs/{org_id}/… (модули)
```

1. Регистрация и вход (JWT или cookie).
2. `POST /subscription/trial/start` — 14 дней, статус `trial`.
3. `POST /subscription/trial/select-module` — один модуль на выбор (плюс всегда доступны **M05**, **M15** на trial).
4. `POST /organizations` — с учётом лимита тарифа (на trial обычно 1 org).
5. `POST /organizations/active` — зафиксировать рабочую org.
6. Модульные экраны — CRUD-скелет и спец-ручки ниже.

Оплата (dev): `POST /subscription/checkout` → при `PAYMENT_MOCK_ENABLED=true` в ответе `mock_complete_url`; завершение — **`POST /billing/mock/complete/{payment_id}`** (только владелец, auth). Webhook `POST /billing/yookassa/webhook` в mock принимает JSON без HMAC.

**Оплата (prod):** `PAYMENT_MOCK_ENABLED=false`, в `.env` задать `YOOKASSA_SHOP_ID`, `YOOKASSA_SECRET_KEY`, `PAYMENT_RETURN_URL` на боевой фронт. Checkout ведёт на redirect ЮKassa; успех приходит на **`POST /api/v1/billing/yookassa/webhook`** (подпись HMAC + сверка `get_payment` на backend). Подробно — `docs/backend/integraciya-yookassa.md`.

После успешной оплаты статус подписки `pending_activation`, купленный тариф в `pending_tariff_code`; **пока не вызван** `POST /subscription/activate-pending`, действуют правила trial (М05, М15, выбранный модуль), а не матрица оплаченного тарифа. `GET /subscription/me` отдаёт также `billing_period`, `period_end`, `trial_active` (trial ещё действует при `pending_activation`).

## Таблица модулей → API

Базовый префикс модулей: **`/api/v1/orgs/{org_id}/<resource>`**.  
Все требуют **auth** + **доступ к org** + **`require_module("Mxx")`** (кроме публичных и cockpit).

| Код | Название (кратко) | Список/создание (скелет) | Доп. ручки | Док ТЗ |
|-----|-------------------|---------------------------|------------|--------|
| — | Публичная витрина | `GET /public/billing`, FAQ в ответе | `GET /public/modules`, `GET /public/modules/{code}` (неизвестный код → 404); `GET /public/legal-documents`, `GET /public/document-forms`; leads `connection`, `special-tariff` | `02`, `06`, `30` |
| — | Организации | `GET/POST /organizations`, `GET/PATCH /organizations/{id}`, active | `details` — реквизиты с валидацией (ИНН/КПП/ОГРН…), merge PATCH, `details_schema` в `GET/{id}` | `04` |
| — | Подписка | `/subscription/me`, trial, checkout, upgrade, webhook | `POST /billing/mock/complete/{id}` | `05` |
| M01 | Аудит | `GET/POST …/audit`, `GET …/audit/{id}` | `GET …/audits/checklist`; `GET/POST/PATCH …/audits/{id}/items`; `GET/PUT …/remediation-plan`; `POST …/photos`; `POST …/sync`, `…/share` (`expires_at` в ответе, TTL `PUBLIC_AUDIT_SHARE_TTL_DAYS`), `…/documents/word` (?`async=true` → `GET …/jobs/{task_id}`); `GET /public/audit-reports/{token}` — сводка для руководителя (без сырого `payload`; истёкший токен → 404) | `07` |
| M02 | Предписания | `…/prescriptions` (обход: `stage`, `audit_inspection_id`, `workflow_status`, просрочка) | `PATCH …/prescriptions/{id}`; `GET/POST/PATCH …/violations`; `POST …/documents/word` (?`async=true` → jobs); `POST …/documents/excel` (сводка в files) | `08` |
| M03 | Инструкции | `…/instructions` (+ `workflow_status`, `published_at`, `review_due_date`) | `PATCH …/instructions/{id}`; `POST …/publish`; **`POST …/documents/word`**, **`…/excel`** → `files` (краткая выгрузка) | `09` |
| M04 | Пакет документов | `…/document_pack` | `GET …/deliverables` (`template_code` на разделах), `POST …/questionnaire`, `POST …/generate` (`include_readme_docx?`, + poll jobs → zip в files); внутри ZIP — docx-заглушки разделов по `template_code` (`document_pack.section_word`), титул `document_pack.readme_word` — `plan-m04-polnyj-sostav.md` | `10` |
| M05 | Обучение | `…/training` | `GET/POST/PATCH …/employees/{id}` (архив `archived`, `duplicate_warning`); `GET/POST/PATCH …/departments/{id}`; `GET …/employees/{id}/training-eligibility?on_date=` (табель `TimesheetQueryPort` → БД М07); `POST …/employees/documents/training-journal/excel` (заглушка → files); импорт: **`POST …/imports/{type}`** (`zup_employees` при ФИО пишет `employees`/`departments` этой org, `employees_excel` без схемы → 400) + **`GET …/imports/jobs/{id}`** (`created_count`, `duplicate_warnings`; неизвестный `type` → 404, без `file_b64`/схемы → 400); legacy `POST/GET …/employees/import` (202, допускает постановку без файла) | `11` |
| M06 | Стажировки | `…/curricula` | `PATCH …/curricula/{id}`; `POST …/approve`; `GET/POST …/internships`; `GET …/internships/{id}/shift-readiness`; **`POST …/curricula/{id}/documents/word`**, **`…/excel`**; **`POST …/internships/{id}/documents/word`**, **`…/excel`** → `files` (краткая выгрузка) | `12` |
| M07 | Табель | `…/timesheet` | `PATCH …/timesheet/{id}`; `GET …/grid?year&month`; `PUT …/cells`; `GET …/export-t13?year&month` (JSON `rows` + `template_code` `timesheet.t13_xlsx`; `?save_file=true` → `file_id` / xlsx в files) | `13` |
| M08 | Медосмотры | `…/medical` | `PATCH …/medical/{id}`; `POST …/activate`, `…/close`; `GET …/eligible-employees`; **`POST …/{id}/documents/word`**, **`…/excel`** → `files` (краткая выгрузка, не макет Б) | `14` |
| M09 | Прививки | `…/vaccination` (+ `employee_id`, `record_status`, просрочка) | `PATCH …/{id}`; `GET …/calendar?year=`; `GET …/employees/{id}/card`; `GET …/overdue`; `POST …/bulk`; **`POST …/{id}/documents/word`**, **`…/excel`** → `files` (краткая выгрузка) | `15` |
| M10 | Проф. риски | `…/risk_assessment` (+ `severity`, `probability`, `risk_score`) | `PATCH …/{id}`; `GET …/{id}/score`; **`POST …/{id}/documents/word`**, **`…/excel`** → `files` (краткая выгрузка) | `16` |
| M11 | СОУТ | `…/sout` (+ `workplace_number`, факторы) | `PATCH …/{id}`; `POST/GET …/imports`, `PATCH …/imports/{id}/mapping`, `POST …/imports/{id}/commit`; `GET …/export/fgis-xml`; **`POST …/{id}/documents/word`**, **`…/excel`** (сводка в `files`, не XML ФГИС) | `17` |
| M12 | СИЗ | `…/ppe` (+ выдача, срок замены) | `PATCH …/{id}`; `GET …/etn/search`; `GET …/overdue-replacements`; `POST …/from-risk/{risk_card_id}`; **`POST …/{id}/documents/word`**, **`…/excel`** → `files` (краткая выгрузка) | `18` |
| M13 | Происшествия | `…/incidents` | enriched `POST`; `PATCH …/{id}`; этапы/вложения/аналитика; **`POST …/{case_id}/documents/word`**, **`POST …/documents/excel`** → `files` | `19` |
| M14 | Наряды-допуск | `…/work_permits` | enriched `POST`; `PATCH …/{id}`; `POST …/participants`; `GET …/validation-preview`; `POST …/issue`, `…/daily-check`, `…/extend`, `…/close`, `…/void`; **`POST …/{id}/documents/word`**, **`…/excel`** → `files` | `20` |
| M15 | Пульт | `GET /cockpit/summary`, `GET /cockpit/tasks`, `GET /cockpit/orgs/{org_id}/radar`, `GET /cockpit/feed` (?`organization_id=`), `GET /cockpit/orgs/{org_id}/feed`, **`POST /cockpit/reports/summary-word`**, `GET /cockpit/files/{file_id}`, **`POST /cockpit/orgs/{org_id}/share`** (`expires_at`, TTL `PUBLIC_COCKPIT_SHARE_TTL_DAYS`) | read-model без Rabbit; краткая Word-сводка в `files`; `radar`: направления по org (M02 просрочки нарушений, M05 даты в `payload`, M07 `blocks_training`; мед/аудит — `no_data` + `empty_reason`); `tasks` = события incident/permit (in-process) + просрочки M02/M05/M07; лента 90 дней; snapshot unique на user; `GET /public/cockpit-reports/{token}` — снимок radar/feed без ФИО, `employee_id` и заголовков событий (истёкший токен → 404); UI `/p/cockpit/:token` | `21`, `handoff-m15-pult.md` |
| M16 | План мероприятий | `…/ot_plan` | годовой план/collect/budget; **`POST …/annual/{year}/documents/word`**, **`…/excel`** | `22` |
| M17 | СФР | `…/sfr` | кейс/переносы/calculation; **`POST …/{case_id}/documents/word`**, **`…/excel`**; admin `GET/POST /admin/sfr/activities`, **`PATCH/DELETE /admin/sfr/activities/{id}`** | `23` |
| M18–M21 | 3D / экзамен / чатбот / оборудование | `…/plant3d`, `…/exams`, `…/chatbot_courses`, `…/equipment` | M18: `…/plant3d/layers/catalog`, `…/{site_id}/layers`, **`POST …/plant3d/{site_id}/documents/word|excel`**; M19: `POST …/exams/{id}/public-link`, finish public; **`POST …/exams/{id}/documents/word|excel`**; M20: `…/ai-draft`, `…/publish`, `…/public-link`, `POST …/chatbot_courses/{id}/messages`, public chat (`agent_status`, `steps[]`); **`POST …/chatbot_courses/{id}/documents/word|excel`**; M21: `…/equipment/{id}/qr`, inspections; **`POST …/equipment/{id}/documents/word|excel`** → `files` (краткая выгрузка) | `24`–`27` |
| — | Файлы / jobs | `GET …/files/{file_id}` | `GET …/jobs/{task_id}` после async word / М04 generate; импорты М05 — `GET …/imports/jobs/{id}` | `33` |
| — | Админка | `/admin/*` | `is_superuser` — запись; **`user_profiles.is_operator`** — чтение; **`GET /admin/audit-log`**; чек-лист CRUD + **DELETE** + import JSON/CSV; `PATCH/DELETE /admin/sfr/activities/{id}`; заявки (письмо оператору по SMTP); справочники; demo-pack Д; **`POST /admin/reference-imports/{kind}/validate\|apply`**, `GET …/jobs/{id}` (`committed_to_target: false`); UI `/admin/checklist`, `/admin/sfr-activities`, `/admin/reference-imports` | `31`, `32` |
| — | Профиль/ПДн | `/profile/*`, `/privacy/*` | `POST /privacy/requests` (БД), `PATCH /privacy/me/consents` (`mailing_opt_in`) | `30` |

Формат скелета: `GET` → массив `{id, title, status, payload}` (М02/М03 — см. доп. поля в таблице); `POST` → body `{title, status?, payload?}`. Для М02 в `payload` при создании можно передать `stage`, `audit_inspection_id` (UUID строкой).

### М01: выдача Word

- Синхронно (по умолчанию): `POST …/documents/word` → JSON `{file_id, download_path, mime_type, …}`.
- Скачивание: `GET download_path` (тот же org в path).
- `?async=true` — `{task_id}`; polling `GET …/jobs/{task_id}` → `pending` | `done` (с `file_id`) | `failed`; скачивание тем же `GET …/files/{file_id}`. Нет брокера → **503** на постановку задачи.

## Gaps для фронта (не ждать в API сейчас)

Сверка OpenAPI с ТЗ `07`–`33` и `audit-dorabotki.md`:

| Область | Что отсутствует или упрощено |
|---------|------------------------------|
| Регистрация | captcha stub; каталог юр. документов — `GET /public/legal-documents` (версии в БД после seed) |
| Организации | полная схема реквизитов приложения Д — частично (`details` JSONB) |
| Заголовок `X-Organization-Id` | не реализован; только path + active org |
| М01 | Word: секции приложения Б + файл-шаблон `storage_key`; диаграммы/полный макет — нет |
| М02–М21 | краткие Word/Excel в `files` для М02–М21 (registry, не макет §7.1); полные макеты приложения Б — нет |
| Документы | шаблоны Б на диске + сид; каталог форм — `GET /public/document-forms`; каркас `admin/reference-imports` есть, полный нормативный импорт приложения Г (файлы заказчика) — нет |
| CORS | в `api/app.py` — `CORSMiddleware`, env `CORS_ORIGINS` (дефолт `http://localhost:5173`, `http://localhost:3000`); без прокси достаточно для local dev |
| ЮKassa | нужны env; иначе только mock |
| Приёмка §11 | массовые импорты; xlsx Т-13 через `timesheet.t13_xlsx` (+ опц. `save_file`); журнал М05 / сводка М02 Excel — заглушки; QR — частично |

Полный реестр: **`docs/backend/audit-dorabotki.md`** (R-005…R-018).

## Миграции Alembic

Линейная цепочка после merge параллельных веток от `75d970ff23dc`:

`a5e0f31d2cae` → `75d970ff23dc` → … → `e2f3a4b5c6d7` → `f1a2b3c4d5e6` (cockpit events) → `f3b4c5d6e7f8` (`is_operator`) → `a1b2c3d4e5f9` (UUID/timestamp defaults) → `c4d5e6f7a8b0` (`reference_import_jobs`) → **`d5e6f7a8b9c1` (pgvector RAG М20, head)**.

На чистой БД: `make migrate` или `poetry run alembic upgrade head`. Одна голова: `alembic heads` → `d5e6f7a8b9c1`.

## Локальный стенд

См. `docs/backend/lokalnaya-proverka.md`: `make migrate`, seed каталога, `make test`, uvicorn на `:8000`, health `GET /health`.

**Межмодульно (§8):** `TimesheetQueryPort` — `domains/timesheet/application/ports.py`; реализация `SqlAlchemyTimesheetQueryPort` (`timesheet_day_cells`, коды неявки); заглушка `stub_timesheet_query.py` — только для изолированных тестов. Доменные события: `infrastructure/events/domain_publisher.py`, `EVENTS_ENABLED` (Rabbit + in-process fallback); очереди `fastapi.incident.created`, `fastapi.work_permit.issued`.

## Документы для UI-команды

- `docs/backend/handoff-frontend.md` (этот файл)
- `docs/backend/karta-openapi.md`
- `docs/backend/03-autentifikaciya-i-profili.md` … `33-generaciya-dokumentov-i-fayly.md`
- `docs/backend/34-priemka-backend.md` — чеклист «готово к фронту»
- `docs/backend/mvp-handoff-checklist.md` — сверка §4–§11, env, seed, `make acceptance`