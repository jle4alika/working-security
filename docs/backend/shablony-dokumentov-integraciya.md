# Интеграция шаблонов документов (плагины рендеринга)

**ТЗ:** приложение Б (`32-spravochniki-formy-import-prilozheniya.md`), генерация (`33-generaciya-dokumentov-i-fayly.md`).

Цель: модули М01–М21 собирают **контекст** в application-слое; infrastructure только подставляет данные в Word/Excel/ZIP по **коду шаблона**, без знания бизнес-правил.

## Текущая реализация (dev)

| Файл | Назначение |
|------|------------|
| `backend/api/infrastructure/document_generation/registry.py` | `RenderRequest`, `TemplateRegistry`, `render_document()` |
| `backend/api/infrastructure/document_generation/renderer.py` | `render_simple_docx`, встроенные регистрации |
| `backend/api/infrastructure/document_generation/bootstrap_db_templates.py` | MIME/suffix и файловые рендереры из `document_templates` при старте API |
| `backend/api/infrastructure/document_generation/docx_template_file.py` | Подстановка `{{key}}` в `.docx` на диске |
| `backend/api/infrastructure/document_generation/template_paths.py` | `storage_key` → путь относительно `backend/` |
| `backend/templates/app_b/*.docx` | Плейсхолдеры М01, М02, М04 (сид `seed_catalog.py`) |
| `backend/api/infrastructure/document_generation/__init__.py` | Публичный API; `bootstrap_builtin_templates()` при импорте |
| `backend/api/domains/ot/infrastructure/persistence/file_access.py` | `FileAccessService`: рендер → `LocalFileStorage` + строка `files` |
| `backend/api/presentation/v1/audit/routers.py` | `POST …/documents/word` → `file_id`, `download_path` |

### Встроенные коды шаблонов

| `template_code` | Формат | Назначение |
|-----------------|--------|------------|
| `builtin.simple_docx` | DOCX | Заголовок + список абзацев из `context` |
| `audit.report_word` | DOCX | Отчёт М01; секции приложения Б + контекст: `title`, `paragraphs`, `organization_id`, `payload`, `penalties`, `items`, `remediation_plan`, опц. `sections` |
| `prescriptions.prescription_word` | DOCX | М02; `violations`, `round_id` |
| `document_pack.readme_word` | DOCX | Титул пакета М04 |
| `document_pack.section_word` | DOCX | Заглушка раздела внутри ZIP М04 (этап 2 MVP) |
| `timesheet.t13_xlsx` | XLSX | Табель Т-13 (openpyxl, контекст `year`, `month`, `rows[]` с `days[]`) |
| `prescriptions.prescription_xlsx` | XLSX | М02: сводка нарушений (заглушка до макета приложения Б) |
| `training.training_journal_xlsx` | XLSX | М05: журнал инструктажей (заглушка, `employees[]`) |
| `curricula.program_word` / `curricula.program_xlsx` | DOCX / XLSX | М06: краткая выгрузка программы, не учебный план приложения Б |
| `curricula.internship_word` / `curricula.internship_xlsx` | DOCX / XLSX | М06: краткая выгрузка приказа о стажировке, не лист и приказ о допуске |
| `medical.campaign_word` / `medical.campaign_xlsx` | DOCX / XLSX | М08: краткая выгрузка кампании и предпросмотр работников, не список по 29н |
| `sout.workplace_word` / `sout.workplace_xlsx` | DOCX / XLSX | М11: сводка рабочего места; XML ФГИС — отдельная ручка |
| `ppe.issue_word` / `ppe.issue_xlsx` | DOCX / XLSX | М12: краткая выгрузка выдачи, не личная карточка СИЗ |
| `vaccination.event_word` / `vaccination.event_xlsx` | DOCX / XLSX | М09: краткая выгрузка события прививки, не журнал |
| `risk_assessment.card_word` / `risk_assessment.card_xlsx` | DOCX / XLSX | М10: краткая выгрузка карты риска, не отчёт комиссии |

Пример из presentation (М01):

Синхронная выдача Word (R-011):

```python
file_ref = await FileAccessService().save_rendered_document(
    session,
    template_code="audit.report_word",
    owner_user_id=ctx.user_id,
    organization_id=org_id,
    context=await _audit_report_context(session, org_id, audit),
)
# Ответ API: file_id, download_path → GET /api/v1/orgs/{org_id}/files/{file_id}
```

Низкоуровневый рендер (без записи в `files`):

```python
from infrastructure.document_generation import render_document

data = render_document("audit.report_word", organization_id=str(org_id), context={...})
```

## Контракт application (целевой)

Когда появится application-слой модуля:

```text
RenderDocumentCommand(
  template_code, edition_id, organization_id, context: dict, output_format
) → FileReference
```

- `template_code` — ключ в реестре или строка из БД `document_templates`.
- `edition_id` — редакция приложения Б (`reference_editions`).
- `context` — только сериализуемые данные (строки, числа, списки dict); без ORM-объектов.

Renderer **не** импортирует `domains.*`.

## Как добавить новый шаблон (плагин)

### 1. Функция-рендерер

Сигнатура: `Callable[[RenderRequest], bytes]`.

```python
# backend/api/infrastructure/document_generation/templates/m02_prescription.py
from infrastructure.document_generation.registry import RenderRequest
from infrastructure.document_generation.renderer import render_simple_docx

def render_prescription_act(request: RenderRequest) -> bytes:
    ctx = request.context
    return render_simple_docx(
        str(ctx.get("title", "Предписание")),
        [str(line) for line in ctx.get("lines", [])],
    )
```

### 2. Регистрация

**Вариант A — встроенный (до появления БД):** в `renderer.py` внутри `bootstrap_builtin_templates()`:

```python
from infrastructure.document_generation.templates.m02_prescription import render_prescription_act

default_registry.register("prescription.act_word", render_prescription_act)
```

**Вариант B — отдельный bootstrap модуля** (предпочтительно при росте числа форм): файл `bootstrap_templates.py`, импорт из `app.py` после создания приложения.

### 3. Шаблон Word на диске

Каталог в репозитории: **`backend/templates/app_b/`** (путь в БД — поле `storage_key`, относительно корня `backend/`).

- Плейсхолдеры: `{{title}}`, `{{organization_id}}`, `{{inspection_date}}` (точечная нотация `{{payload.field}}` поддерживается).
- При импорте реестра (`bootstrap_builtin_templates`) три файла репозитория подключаются сразу, без строки в БД: `M01_audit_report.docx` → `audit.report_word`, `M02_prescription.docx` → `prescriptions.prescription_word`, `M04_pack_readme.docx` → `document_pack.readme_word`. Так выгрузка (в том числе Celery) не обходит файл, если каталог `document_templates` пуст.
- Поверх файла дописываются только уже существующие поля контекста: секции отчёта М01; у предписания — ступень, статус, нарушения; у титула М04 — `org_name`, `inn`, `address`, `head_fio`, если они непустые.
- При старте API `bootstrap_template_metadata_from_db()` по-прежнему перерегистрирует рендерер по `storage_key` из БД (непустой `.docx`).
- Пустой `storage_key` в БД не сбрасывает файловый рендерер репозитория.
- Файл отсутствует на диске — warning и fallback на встроенный рендерер.

### 4. Вызов из use-case

```python
body = render_document(
    "prescription.act_word",
    edition_id=str(edition_id),
    organization_id=str(org_id),
    context=PrescriptionDocumentMapper.to_context(entity),
)
# далее: storage.save_bytes(body, ".docx") + FileObjectModel
```

## Celery и большие пакеты (М04)

Синхронно: малые DOCX (таймаут HTTP — в settings).  
Асинхронно: задача Celery вызывает тот же `render_document` / `zip_builder`, результат — в `files` + статус job (`33`).

Пока в репозитории только `celery_workers/tasks/example.py` — при добавлении задачи импортировать `render_document`, не дублировать логику в task.

## Bootstrap из БД

1. При импорте: `bootstrap_builtin_templates()` — встроенные рендереры и файлы `backend/templates/app_b/*.docx`, если они лежат на диске.
2. При старте FastAPI (`app.py` lifespan): `try_bootstrap_template_metadata_from_db()` читает `document_templates` (`template_code`, `storage_key`) и регистрирует метаданные и файловые `.docx`-рендереры. Нет таблицы / нет строк / БД недоступна — без падения.
3. Сид: `presentation/v1/seed_catalog.py` — идемпотентный досев редакций и строк `document_templates` (тарифы при повторе не дублируются).

## Тесты

1. Unit: регистрация + `render_document("…", context=fixture)` — размер > 0, без исключения.
2. `tests/unit/domains/ot/test_file_access.py::test_save_rendered_document_creates_file_record` — запись в `files` и байты на диске (temp storage).
3. `tests/unit/infrastructure/test_bootstrap_db_templates.py` — bootstrap метаданных из БД.
4. API М01: `tests/api/test_audit_m01.py` — ответ с `file_id` / `download_path`; скачивание через `GET …/files/{file_id}` и `FileAccessService`.
5. Golden: `tests/unit/infrastructure/test_golden_audit_docx.py` — размер ZIP-сигнатуры + SHA256 снимка текста абзацев.
6. Golden/size XLSX Т-13: `tests/unit/infrastructure/test_golden_t13_xlsx.py`; регистрация xlsx-кодов — `test_xlsx_templates_registered.py`.
7. Файловый шаблон: `tests/unit/infrastructure/test_docx_storage_renderer.py`.

## Чеклист перед продакшеном

- [x] Миграция `document_templates`, `module_deliverables` (R-010)
- [x] Редакции: `source_uri`, unique `(code, version)` + демо-сид (R-013)
- [ ] Каждый вид документа из MD модуля имеет `template_code` в реестре или БД (М01–М04, М05/М07 xlsx-заглушки — в реестре + сид)
- [x] Запись в `files` и проверка org при выдаче (R-011)
- [x] Golden-снимок текста DOCX М01 (`test_golden_audit_docx.py`)

## См. также

- `docs/backend/audit-dorabotki.md` — R-008, R-010–R-012
- `docs/backend/33-generaciya-dokumentov-i-fayly.md`
- `docs/backend/32-spravochniki-formy-import-prilozheniya.md`