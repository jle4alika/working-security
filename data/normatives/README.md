# Демо-пакет нормативов (DEMO)

**Не является** приложениями А/Б/Г заказчика и **не** подставляется за утверждённый корпус ТЗ.

## Состав

| Файл | Назначение | Импорт |
|------|------------|--------|
| `checklist_m01.json` / `.csv` | ~40 пунктов чек-листа М01 | `POST /api/v1/admin/audit-checklist/import` или `…/import/file` |
| `etn_767n_demo.csv` | Демо-профессии ЕТН для поиска М12 | Подхватывается `domain/ppe/ppe_rules.py` при импорте модуля |
| `hazards_m10.json` | Демо-опасности для карт риска | `domain/risk_assessment/hazard_demo.py` |
| `employees_demo.xlsx` | Реестр работников (схема `employees_excel.json`) | org import / справка для приложения Г |
| `sout_demo.csv` | Рабочие места СОУТ | `POST …/orgs/{org_id}/sout/imports` |
| `exam_questions_demo.json` | Банк вопросов | `POST /api/v1/admin/reference-imports/appendix_g_exam_questions/apply` |

## Редакция приложения А (чек-лист)

Пункты демо-чек-листа ссылаются на пару **`app_a` / `demo-2026`**.

После миграций и сида (`seed_catalog` при старте API) в таблице `reference_editions` появляется эта редакция. Проверка: `GET /api/v1/admin/reference-editions` — в списке есть `code=app_a`, `version=demo-2026`.

Импорт JSON/CSV из этого каталога:

1. Войти суперпользователем (`is_superuser`).
2. Загрузить `checklist_m01.json` через `POST /api/v1/admin/audit-checklist/import` (тело `{ "items": … }` из файла) **или** `…/import/file` с multipart.
3. В ответе должны быть пункты с привязкой к редакции `app_a` / `demo-2026`.

Если импорт ругается на «редакция не найдена» — выполните сид каталога (перезапуск приложения с пустой БД + bootstrap или ручной вызов сидера из `seed_catalog.py`).

## Правила

- Все записи помечены **ДЕМО** в текстах или метаданных `demo: true`.
- Apply reference-import для demo kind: `stats.committed_to_target=true` означает снимок в `reference_import_jobs`, **не** запись в боевые нормативные таблицы.