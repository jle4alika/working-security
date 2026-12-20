# Приложения А–Г: справочники, формы, правила, импорт

**ТЗ:** §10.2, §7.1, §10.2.Д–Г, §12.

## Роль backend

Программист **не сочиняет** нормативное наполнение. Backend хранит:

- Версию редакции (`edition_id`, `valid_from`).
- Импорт пакетов из подготовленных файлов заказчика.
- Валидацию по утверждённым схемам приложения Г.

## Приложение А — справочники

| Область | Домен | Механизм |
|---------|-------|----------|
| Аудит пункты | `audit` | admin + bulk import (JSON/CSV) |
| Опасности/риски | `risk_assessment` | seed + version |
| СИЗ ЕТН 767н | `ppe` | тяжёлый импорт, отдельная миграция/файл |
| Программы обучения | `curricula` | |
| Мед. факторы 29н | `medical`, `sout` | |
| Прививки | `vaccination` | |
| Наряды | `work_permits` | |
| Оборудование | `equipment` | |
| СФР мероприятия | `sfr` + admin | |

Таблица `reference_editions` (code, version, published_at, source_uri).

### М01 — чек-лист (приложение А)

- `GET /api/v1/admin/reference-editions` — редакции для привязки пункта.
- `GET /api/v1/admin/audit-checklist` — query `edition_id`, `industry_block`; в ответе `edition` (снимок редакции).
- `POST /api/v1/admin/audit-checklist/import` — JSON `{ "items": […] }`; валидация `edition_id` по FK `reference_editions`; при ошибке в строке импорт не коммитится.
- `POST /api/v1/admin/audit-checklist/import/file` — `multipart`: поле `file` (`.json` или `.csv`), опц. `default_edition_id`.
- CSV: колонки `text` (обяз.), `industry_block`, `edition_id` или `edition_code`+`edition_version`, `penalties` (JSON-строка).
- Специалист: `GET …/orgs/{org_id}/audits/checklist` — те же фильтры и поле `edition`.

## Приложение Б — формы

`infrastructure/document_generation/templates/{edition}/…`

- Word/Excel шаблоны с плейсхолдерами.
- Реестр форм: `document_templates` (module_code, template_code, edition_id, storage_key).
- Генерация только через application `RenderDocumentCommand`.

## Приложение В — правила

Конфигурация в БД или YAML под контролем версий заказчика:

- Пороги риска, веса пульта, формулы СФР, 0,2% бюджета, сроки пересмотра.

`domains/config_rules` — read-only для модулей, write — admin.

## Приложение Г — импорт

Единый фасад `domains/imports`:

| Тип | Парсер |
|-----|--------|
| Работники | Excel columns map |
| Табель 1С | zup |
| СОУТ | multi-format |
| Минтруд | registry |
| Вопросы экзамена | Excel |

Статусы job: `pending/running/partial_failed/done`; отчёт ошибок построчно.

### Контракт admin-импорта нормативов (приложение Г, без файлов заказчика)

До передачи реальных пакетов с диска заказчика backend **не** содержит XSD и нормативных констант содержимого. Зафиксирован только **пайплайн** и API — парсеры подключаются по утверждённым схемам (У-3).

| Шаг | Назначение |
|-----|------------|
| 1 | `POST /api/v1/admin/reference-imports/{kind}/validate` — `multipart/form-data`: поле `file` (`.zip` или один `.xlsx`/`.json` по `kind`), опц. `edition_code`, `edition_version`. Ответ: `{ "valid": bool, "errors": [{ "row", "field", "message" }], "summary": {…} }` без записи в БД. |
| 2 | `POST /api/v1/admin/reference-imports/{kind}/apply` — те же поля + опц. `dry_run: false`. Создаёт job `reference_import_jobs`; при `dry_run=true` — только отчёт, как validate. |
| 3 | `GET /api/v1/admin/reference-imports/jobs/{job_id}` — `{ "status", "kind", "edition_id", "errors", "stats", "finished_at" }`. |

Реализовано: `presentation/v1/admin/reference_imports.py`, таблица `reference_import_jobs` (миграция `c4d5e6f7a8b0`). Демо JSON без файлов заказчика: `api/data/demo_packs/appendix_g_employees_demo.json`, `appendix_g_exam_questions_demo.json`. Apply пишет job и снимок разобранного файла. Для demo kind (`appendix_g_employees`, `appendix_g_exam_questions`) при успешной валидации `stats.committed_to_target=true` означает снимок в `reference_import_jobs.payload`, **не** запись в боевые нормативные таблицы. Для остальных kind — `false`, пока нет схем заказчика. Kind без демо-парсера проходит реестр, validate возвращает `valid: false`. UI: `/admin/reference-imports`.

Допустимые `kind` (реестр расширяемый, неизвестный → **404**):

| `kind` | Целевые таблицы / артефакты |
|--------|-----------------------------|
| `appendix_g_employees` | схема карточки работника/подразделения (валидация без org) |
| `appendix_g_training_programs` | `curriculum_programs` |
| `appendix_g_medical_factors` | справочники `medical` / `sout` |
| `appendix_g_ppe_etn` | нормы СИЗ (отдельный воркер) |
| `appendix_g_exam_questions` | банк вопросов |
| `appendix_b_forms_manifest` | `document_templates` + бинарные файлы в `backend/templates/{edition}/…` |

Правила:

- Ошибка валидации в файле → job `partial_failed` или отклонение на validate; **частичный коммит одного логического файла запрещён**.
- `edition_id` (или пара code+version) обязан существовать в `reference_editions` до apply.
- После apply формы Б подхватывает `bootstrap_db_templates` (рестарт API / воркера).
- Нормативные пакеты Г — **только admin**; org-контур `imports/{type}` — операционные данные организации (работники, табель).

## API

`POST /api/v1/orgs/{org_id}/imports/{type}` + `GET …/imports/jobs/{id}`

Реализовано (М05, AG-12):

| `type` | Модуль | Таблица job | Примечание |
|--------|--------|-------------|------------|
| `zup_employees` | M05 | `employee_import_jobs` | CSV, `file_b64` обязателен. Распознанные ФИО пишутся в `employees` этой org; подразделение — в `departments`, только если имя уже есть в разборе |
| `employees_excel` | M05 | `employee_import_jobs` | схема `api/data/import_schemas/employees_excel.json`; без схемы → 400. Отдельного парсера нет: после схемы тот же CSV-разбор и та же запись в реестр |

Неизвестный `type` → **404**. Невалидное тело / пустой разбор файла → **400** (не успех с пустым job).

Успешный разбор с ФИО создаёт работников только в org запроса. Дубликат ФИО — как ручное создание: вторая запись и `duplicate_warning` в `payload.duplicate_warnings` job. Колонки, которых нет в разборе, не выдумываются (табельный номер в карточку не пишется).

Legacy: `POST/GET …/employees/import` — совместимость, допускает job без файла.

Публичный каталог: `GET /api/v1/public/legal-documents`, `GET /api/v1/public/document-forms`.

Демо-пак приложения Д (макеты кабинета, не норматив): `POST /api/v1/admin/demo-pack/app-d/import` — идемпотентный сид из `backend/api/data/demo_packs/app_d_demo.json`.

## Приёмка

Наличие файла XML недостаточно — валидация XSD из приложения (когда утверждено).