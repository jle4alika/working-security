# План полного состава пакета М04 (ТЗ §7)

**Связь:** `10-modul-m04-paket-dokumentov.md`, `33-generaciya-dokumentov-i-fayly.md`, `05-m04-paket-dokumentov.md` (фронт).

## Цель

Архив ZIP строится из строк `module_deliverables` (модуль `M04`) и карты **нормативных путей** в коде (`M04_ARCHIVE_PATH_BY_CODE` в `document_pack.py`), без захардкоженного списка сотен файлов в `zip_builder`.

## Текущая реализация (dev, 2025-12-11)

| Элемент | Статус |
|---------|--------|
| API: deliverables, questionnaire, generate + jobs | готово |
| `Оглавление.txt`, `О пакете.txt` (пробелы анкеты) | готово |
| Папки разделов §7: заглушки `.docx` (`document_pack.section_word`) по `template_code` deliverables | готово (MVP этап 2) |
| Титул Word из `M04_pack_readme.docx` внутри ZIP (опция `include_readme_docx`) | готово |
| Подстановка реквизитов, склонение ФИО, сотни Word по приложению Б | **не в объёме** |

## Нормативная структура архива (этап 1)

Корень архива — служебные файлы; разделы — каталоги с префиксом порядка:

| `module_deliverables.code` | Путь в ZIP | Примечание |
|---------------------------|------------|------------|
| `pack_readme_word` | `00_Титул/Титульный_лист.docx` | шаблон `document_pack.readme_word` |
| `section_suot` | `01_СУОТ/О_разделе.docx` | `document_pack.section_word` |
| `section_training` | `02_Обучение/О_разделе.docx` | обучение, инструктажи |
| `section_medical` | `03_Медосмотры/О_разделе.docx` | медосмотры |
| `section_vaccination` | `04_Прививки/О_разделе.docx` | прививки (связь М09) |
| `section_ppe` | `05_СИЗ/О_разделе.docx` | СИЗ, связь М12 |
| `section_ppe_input_control` | `05_СИЗ/Входной_контроль_инструкция.docx` | конструктор М12 |
| `section_risks` | `06_Профриски/О_разделе.docx` | М10 |
| `section_dangerous_works` | `07_Опасные_работы_776н/О_разделе.docx` | лист анкеты `dangerous_works` |
| `section_fire` | `08_Пожарная_безопасность/О_разделе.docx` | |
| `section_emergency` | `09_ЧС_и_ГО/О_разделе.docx` | |
| `document_pack_zip` | *(не вкладывается)* | артефакт скачивания, не файл внутри себя |

Неизвестные коды из БД → `99_Прочее/{code}.txt`.

## Анкета (4 листа)

Обязательные листы: `general`, `employees`, `responsible`, `dangerous_works`.

Обязательные поля — см. `QUESTIONNAIRE_REQUIRED_FIELDS` в `document_pack.py`. Ключи с префиксом `_` не участвуют в пробелах.

## Этап 2 (MVP, закрыт)

1. **MVP (dev):** для каждого M04-deliverable с `template_code` в `module_deliverables` — вложение в ZIP через `render_document` / реестр (тот же путь, что Celery `documents.render` → `FileAccessService`). Разделы: встроенная заглушка `document_pack.section_word`; титул — `document_pack.readme_word` / файл `M04_pack_readme.docx`.

## Этап 3 (волна 2 post-MVP)

1. **Готово:** `POST …/generate` подмешивает org из `organizations` + анкету в контекст рендера; deliverables обогащаются из `document_templates` (`storage_key` / `edition_id`); файловый шаблон титула при непустом `storage_key` — через реестр как при `documents.render`.
2. **Golden:** `expected_m04_archive_paths()` + `test_golden_m04_zip_paths.py` (демо-org, список путей без хардкода сотен файлов).
3. **Дальше:** полная подстановка реквизитов/сотрудников, хеши заглушек, `PackSchemaVersion`, Word приложения Б по разделам (AG-14).

## Этап 4+

1. Рендер каждого раздела из полных шаблонов `document_templates` + employees (AG-14).
2. Жёлтая подсветка в Word — на стороне шаблона; в ZIP дублировать список в `О пакете.txt`.
3. Golden ZIP: сравнение хешей содержимого после стабилизации шаблонов.
4. `PackSchemaVersion` в `DocumentPackRun` для повторной загрузки опросника.

## Приёмка этапа 1

- [x] Сид `MODULE_DELIVERABLES` для M04 расширен разделами.
- [x] `POST …/generate` кладёт в job контекст с путями по таблице выше.
- [x] Unit-тесты: пробелы анкеты, состав ZIP, docx-разделы и опциональный docx-титул.
- [ ] E2E: Celery + скачивание файла пакета (ручная проверка в `lokalnaya-proverka.md`).

## Финальная проверка

- [ ] Сверка списка deliverables с чек-листом §7.1 на фронте (`01-obolochka-i-komplektnost.md`).
- [ ] Полный нормативный комплект Word/Excel по ТЗ — отдельный эпик после шаблонов приложения Б.