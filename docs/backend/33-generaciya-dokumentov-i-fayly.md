# Генерация документов и файловое хранилище

**ТЗ:** §7.1, все модули с Word/Excel, §11.

## Слой `infrastructure/document_generation`

| Компонент | Назначение |
|-----------|------------|
| `docx_renderer` | python-docx / шаблоны |
| `xlsx_renderer` | openpyxl (`timesheet.t13_xlsx`, заглушки М02/М05) |
| `zip_builder` | пакет М04 |
| `task_enqueue` | Celery |

## Application контракт

```text
RenderDocumentCommand(
  template_code, edition_id, organization_id, context: dict, output_format
) → FileReference
```

Контекст собирает use-case модуля; renderer **не** знает бизнес-правил.

## Очередность

- Малые документы (< N страниц) — синхронно с таймаутом.
- Пакеты, сводные отчёты — async job, polling `GET /jobs/{id}`.

## Комплектность §7.1

Для каждого модуля в MD указаны виды документов; в БД `module_deliverables(module, code)` — чеклист приёмки.

## Хранение

- `files` таблица: id, org_id, owner_id, mime, size, storage_key, created_at.
- Версионирование: новый file_id при перегенерации (история У).

## Связь с безопасностью

Download только через `FileAccessService` + audit log для ПДн.

## Тесты

Golden file сравнение на фиксированных fixture данных (org «демо»).

М04: `tests/unit/infrastructure/test_document_pack_zip.py` — оглавление, пробелы анкеты, нормативные пути разделов, опция `include_readme_docx`; план состава — `plan-m04-polnyj-sostav.md`.