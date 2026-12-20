# Остаток по ТЗ и источники материалов

**Ветка:** `dev`. **Дата сверки:** 2026-12-20.  
**Источники аудита:** [`../plan-agenty-polnaya-postavka.md`](../plan-agenty-polnaya-postavka.md), [`plan-backend-do-tz.md`](plan-backend-do-tz.md), [`mvp-ostatok-posle-volny.md`](mvp-ostatok-posle-volny.md), [`handoff-frontend.md`](handoff-frontend.md) (Gaps), [`../product/12-priemka-produkta.md`](../product/12-priemka-produkta.md), [`audit-dorabotki.md`](audit-dorabotki.md).

Канон ТЗ: `TZ_Ohrana_truda_55_SaaS (1).docx` у заказчика. В репозитории и в домашнем каталоге на глубину поиска файла нет. Нормативное наполнение программист не сочиняет (У-3, [`32-spravochniki-formy-import-prilozheniya.md`](32-spravochniki-formy-import-prilozheniya.md)).

## Таблица остатка

| Пункт | Статус | Блокер |
|-------|--------|--------|
| NORM-CUSTOMER: приложения А/Г с диска заказчика | ожидает | нет файлов |
| Чек-лист М01 >1000 пунктов (приложение А) | частично: admin import JSON/CSV; **40 пунктов DEMO** в `data/normatives/checklist_m01.json` | нет файлов заказчика |
| ЕТН 767н полная база (М12) | частично: **25 демо-профессий** из `data/normatives/etn_767n_demo.csv` → `ppe_rules.py` | нет файлов |
| База опасностей М10 >100/400 | частично: **18 DEMO** в `data/normatives/hazards_m10.json` → `hazard_demo.py` | нет файлов |
| Медфакторы 29н, прививки 1122н/825 | нет корпуса | нет файлов |
| Импорт приложения Г (работники Excel, программы, СОУТ, банк вопросов) | каркас `admin/reference-imports` + демо JSON для employees/exam_questions; целевые таблицы не заполняются | нет файлов заказчика |
| M04-DOCX: сотни Word приложения Б, golden ZIP по хешам | этап 3 частично (контекст org/анкета, golden путей) | нет файлов |
| Полные макеты §7.1 Word/Excel М01–М21 | краткие выгрузки М01–М21 (API + UI кнопки М03 Excel, М18–М21) | нет файлов |
| R-008 диаграммы и полный Word М01 | частично: секции + `M01_audit_report.docx` | нет файлов |
| M01-OFFLINE: IndexedDB + UX конфликта | очередь `features/audit-offline-sync` + `shared/lib/idb`; `POST …/audits/sync`; статусы `skipped` / `conflict_server_kept` | полный протокол §11 |
| M18-WEBGL | базовая сцена Three.js на странице M18: слои из `GET …/plant3d/{site_id}/layers`, изометрия/сверху | редактор зон, печать A4, ручная расстановка |
| RABBIT-WORKER: консьюмеры пульта вне API | radar/feed in-process; TODO в `onion-sloi.md` | архитектура |
| Word сводки пульта `POST /cockpit/reports/summary-word` | краткая выгрузка в files; кнопка на вкладке Отчёт | полный макет Б — нет файлов |
| SQL-APP-LAYER / R-014 split `domains/ot` | пилот `GET /cockpit/feed`; без SQL в сценариях М08 `medical`, М09 `vaccination`, М10 `risk_assessment`, М12 `ppe` | архитектура |
| AG-22 ORM FK `user_id` | нет | архитектура |
| R-009 admin CRUD справочников §10 | частично | нет API (часть справочников) |
| R-017 Postman e2e / полный §11 backend | smoke + golden М01 | нет приёмки |
| UI-ACCEPT-11: протоколы 21/21 | чеклист в `12-priemka-produkta.md` не закрыт | нет UI |
| Cookie consent API | фронт localStorage | нет API (опционально) |
| `X-Organization-Id` | документировано: только path | архитектура (осознанно) |
| Captcha Redis | stub | нет Redis-captcha prod |
| Письма leads оператору | SMTP-порт; при `SMTP_ENABLED=false` только лог | боевой SMTP — env |
| ЮKassa боевые ключи | код готов | env, не репозиторий |
| Приёмка §11 отдельные случаи (офлайн, массовые импорты, QR) | частично | нет UI + нет файлов |

Закрыто без внешних файлов: демо-пакет `data/normatives/` (40 пунктов чек-листа, редакция `app_a`/`demo-2026` в seed); краткие Word/Excel М03 и М18–М21 (backend + frontend); REF-IMPORT `committed_to_target=true` для demo kind только в `reference_import_jobs`; вынос `select(` из роутеров М08/М09/М10/М12. Rabbit-воркер, cookie API и доплата У-2 без выдуманных цен не делались. Утверждённый корпус А/Г заказчика не подставлялся.

## Что найдено в репозитории

Полного корпуса приложений А/Б/Г нет. Есть каркас и демо.

| Путь | Что это | Использовано |
|------|---------|--------------|
| `backend/templates/app_b/M01_audit_report.docx` | шаблон отчёта М01 | да, `audit.report_word` |
| `backend/templates/app_b/M02_prescription.docx` | шаблон предписания | да |
| `backend/templates/app_b/M04_pack_readme.docx` | титул пакета М04 | да |
| `backend/api/data/demo_packs/app_d_demo.json` | демо приложения Д: 2 пункта чек-листа, реквизиты, 2 шаблона | да, `POST /admin/demo-pack/app-d/import` |
| `backend/api/data/import_schemas/employees_excel.json` | stub-схема колонок работников | да, тип `employees_excel` |
| `backend/fixtures/sout_import_stub.csv` | 2 строки СОУТ | фикстура тестов/импорта |
| `backend/api/presentation/v1/seed_catalog.py` | тарифы, 21 модуль, редакции `app_b`, `document_templates` | да |
| `backend/api/domain/ppe/ppe_rules.py` | 4 демо-кода ЕТН | да, поиск М12 |
| `docs/postman-collection.json`, `backend/docs/openapi.json` | скелет API | да |
| Каталог `data/normatives/` | **демо-пакет DEMO** (README, чек-лист, ЕТН, опасности, СОУТ, работники, вопросы) | да, импорт admin где возможно |
| Файлы `.xlsx` нормативов, сотни `.docx` Б | нет | — |

Соседние пути: шаблон backend указан как `/home/jle4alika/PycharmProjects/fastapi-architecture` (это каркас, не нормативка). Docx ТЗ в репозитории нет. Публичные нормы (приказы 767н, 29н) в интернет не копировались: без файла заказчика нельзя подменять приложение А/Г самодельным корпусом.

Частичный корпус в `docs/backend` или кроме трёх файлов `backend/templates/app_b/` отсутствует.

## Как подключить уже лежащие материалы

Три docx уже сидятся в `document_templates` и подхватываются `bootstrap_db_templates` / `register_repo_docx_templates`. Demo-pack Д импортируется `POST /api/v1/admin/demo-pack/app-d/import`. Схему `employees_excel.json` читает импорт М05. Stub CSV СОУТ — для ручной проверки `POST …/sout/imports`. Дополнительно подключать нечего: остальные шаблоны модулей — встроенные рендереры без файла на диске.

## Что положить для MVP-демо

Каталог (создать при получении файлов): `data/normatives/` в корне репозитория **или** загрузка через будущий admin import. Не коммитить персональные данные заказчика без разрешения.

Минимальный состав демо (не полный ТЗ):

1. `checklist_m01.json` или `.csv` — 30–50 пунктов приложения А (обязательный блок + 1 отраслевой), колонки как в `32-*.md`. Импорт: `POST /api/v1/admin/audit-checklist/import` или `…/import/file`.
2. `etn_767n_demo.csv` — 20–30 профессий для поиска М12 (пока нет отдельной таблицы — расширить seed/редакцию после схемы заказчика).
3. `hazards_m10.json` — 15–20 опасностей для карт риска.
4. `templates/app_b/` — по одному реальному `.docx` на модуль с плейсхолдерами `{{title}}`, `{{organization_id}}` (не сотни файлов).
5. `employees_demo.xlsx` по схеме `employees_excel.json`.
6. `sout_demo.csv` — расширить текущий stub до 5–10 рабочих мест.
7. Банк вопросов экзамена `exam_questions_demo.json` вместо одного `demo_ot`, если заказчик даст файл.

Полный ТЗ: чек-лист 1000+, полная ЕТН, приложения Б/Г целиком — только с диска заказчика.

Публичные тексты приказов можно использовать как справку для схемы колонок, не как замену утверждённого пакета заказчика.

## Очередь агентов

1. **NORM-WAIT** — ждать файлы; не выдумывать пункты.  
2. **REF-IMPORT-API** — каркас готов; дальше парсеры и запись в целевые таблицы после файлов заказчика.  
3. **M04-DOCX** — после появления шаблонов Б.  
4. **M01-OFFLINE** — IndexedDB и UX конфликта на экранах М01 готовы; полный протокол §11 — в UI-ACCEPT-11.  
5. **M15-WORD** — краткая выгрузка и кнопка готовы; полный макет Б и ссылка руководителю — нет.  
6. **M18-WEBGL** — базовая сцена есть; редактор зон, печать A4 и ручная расстановка остаются. **RABBIT-WORKER**, **SQL-APP-LAYER** (остальные роутеры), **UI-ACCEPT-11**.

## Финальная проверка

- [ ] Файлы заказчика лежат в согласованном каталоге или импортированы admin.
- [ ] `seed_catalog` + demo-pack не выдаются за полный корпус.
- [ ] После смены API: `export_openapi.py`, `make test`.
