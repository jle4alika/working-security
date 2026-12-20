# М04 — Пакет документов

**ТЗ:** §7 М04, §11.

## Домен `domains/document_pack`

### Сущности

- `DocumentPackRun` — версия пакета, состояние, архив file_id.
- `QuestionnaireTemplate` — Excel 4-листовый in/out.
- `GapReport` — «О пакете.txt», жёлтые пробелы.

### Application

| Use-case | Описание |
|----------|----------|
| Upload questionnaire | валидация листов, склонение ФИО |
| Build archive | папки СУОТ, обучение, … §7 М04 |
| SIZ input control constructor | связь М12 |
| Re-download | хранение готовых пакетов |

### Данные

Читает: `organizations`, `employees`, ответственные лица, опасные работы 776н, существующие модули.

### API

- POST generate, GET list, GET download zip.
- POST upload questionnaire.

### Фон

Celery для сборки zip + генерация сотен файлов.

### У

Пофайловый состав, повторная загрузка — версия схемы в `PackSchemaVersion`.

### Состав архива (dev)

- Чеклист приёмки: `module_deliverables` (сид `seed_catalog.py`, модуль `M04`).
- Нормативные пути в ZIP: `M04_ARCHIVE_PATH_BY_CODE` в `infrastructure/document_generation/document_pack.py`.
- План полного комплекта §7: [`plan-m04-polnyj-sostav.md`](plan-m04-polnyj-sostav.md).
- `POST …/generate`: тело `{ "include_readme_docx": true }` — вложить титул из `templates/app_b/M04_pack_readme.docx`; разделы с `template_code` в сиде — docx-заглушки в нормативных путях (рендер через общий реестр, как и итоговый ZIP в Celery).