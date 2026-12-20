# План агентов: полная поставка (координация)

**Ветка:** `dev`. **Дата:** 2026-12-20.  
**Срезы:** [backend](backend/plan-agenty-polnaya-postavka.md) · [frontend](frontend/plan-agenty-polnaya-postavka.md).

**M19 / M20** закрыты в коде (2026-12-14): публичные страницы и кабинет ходят в API через features.

Источники: [`backend/ostatok-i-istochniki-materialov.md`](backend/ostatok-i-istochniki-materialov.md), [`backend/mvp-ostatok-posle-volny.md`](backend/mvp-ostatok-posle-volny.md), [`backend/plan-zapusk-agentov-ustaneniye.md`](backend/plan-zapusk-agentov-ustaneniye.md), [`frontend/plan-volny-agentov.md`](frontend/plan-volny-agentov.md), [`product/12-priemka-produkta.md`](product/12-priemka-produkta.md).

## Таблица волн (сквозная)

| Агент / волна | Тема | Статус | Зависимости |
|---------------|------|--------|-------------|
| **M20-E2E** | Публичный курс по QR: `POST /public/courses/{token}/messages` (`action=chat`), publish, чат `/p/course/:token` | **готово** | Ключ `OPENAI_API_KEY` или `LLM_API_KEY`; без ключа — заглушка по опубликованным шагам. Черновики работнику не отдаются |
| **M19-E2E** | Экзамен по QR: start с вопросами, `…/attempts/{id}/finish`, UI `/p/exam/:token` | **готово** | Демо-банк `demo_ot` на сервере; правильные ответы в публичный ответ не входят |
| **IMP-TRIAL** | Импорт работников (создание и обновление), trial `FOR UPDATE`, сид каталога форм | **готово** | Статус job `completed`, счётчики `created_count` / `updated_count`. Приложение Г с диска заказчика — волна NORM |
| **DOCS-M08-12** | Word/Excel M08/M11/M12 (wave H) | **готово** | registry + POST → files, кнопки «краткая выгрузка» |
| **DOCS-M09-10** | Word/Excel M09 прививки, M10 риски | **готово** | по образцу M08: `vaccination.event_*`, `risk_assessment.card_*`; кнопки на экранах M09/M10 |
| **DOCS-M06** | Word/Excel M06 программы и стажировки | **готово** | `POST …/curricula/{id}/documents/word\|excel` и `…/internships/{id}/documents/…`; кнопки «краткая выгрузка» |
| **COORD-GAPS** | Каталог форм, cookie §9.4, подвал витрины, планы поставки | **готово** (фронт) | `GET /public/document-forms`, `product/10-bezopasnost-i-legal.md` |
| **NORM-CUSTOMER** | Нормативный корпус приложений А/Г с диска заказчика (не seed) | **ожидает** | Файлы заказчика; пакет F в `mvp-ostatok` |
| **REF-IMPORT-API** | Каркас `admin/reference-imports` validate/apply/jobs | **частично** | `data/normatives/` + demo JSON; `committed_to_target` только job-снимок |
| **NORM-DEMO-PACK** | Каталог `data/normatives/` (DEMO) | **готово** | не NORM-CUSTOMER |
| **DOCS-M03-M21** | Excel М03; краткие Word/Excel М18–М21 | **готово** | POST `documents/word\|excel` |
| **M15-WORD** | `POST /cockpit/reports/summary-word` + кнопка на вкладке Отчёт | **готово** | краткая выгрузка; ссылка руководителю — нет ручки |
| **M04-DOCX** | Сотни Word приложения Б, golden ZIP, `plan-m04-polnyj-sostav.md` этап 3+ | **ожидает** | M04 zip-builder, `document_templates` |
| **M18-WEBGL** | 3D-площадка, read-model слоёв, тариф extended | **готово** (базовая сцена) | Three.js на странице M18: слои из `GET …/plant3d/{site_id}/layers`, изометрия/сверху. Редактор зон, печать A4, ручная расстановка — вне этого захода |
| **M01-OFFLINE** | Офлайн аудит + синхронизация (§11 отдельный случай) | **готово** | серверный `POST …/audits/sync`; очередь IndexedDB `features/audit-offline-sync` + `shared/lib/idb`; статусы `skipped` / `conflict_server_kept` |
| **RABBIT-WORKER** | Пульт M15: консьюмеры вне API, пересчёт read-model | **ожидает** | TODO в [`backend/onion-sloi.md`](backend/onion-sloi.md); API не ломали |
| **SQL-APP-LAYER** | Вынос SQL из presentation в application layer по модулям (R-014) | **частично** | пилот `GET /cockpit/feed`; М08/М09/М10/М12 сценарии сущности без `select(`; exports М18–М21 ещё с SQL |
| **UI-ACCEPT-11** | Протоколы приёмки §11: 21 модуль UI + сквозные §8 | **черновик** | `product/ui-accept-11-chernovik.md`; ручной «факт» — `product/12-priemka-produkta.md` |
| AG-02 остаток | Webhook `FOR UPDATE`, IP allowlist | **готово (код)** | Боевые ключи магазина ЮKassa — переменные окружения, не код |
| AG-12 | CRUD работники/подразделения, импорт job с обновлением | **готово** | IMP-TRIAL |
| AG-05/14 | Async jobs, тяжёлые документы | **частично** | M04, files/jobs API |
| **ADMIN-WAVE2** | Админка: чек-лист create/import/DELETE, SFR DELETE, UI reference-imports, SMTP по leads | **готово** | без нормативки заказчика; apply не пишет в целевые таблицы |

## Критический путь для «полной поставки»

1. **IMP-TRIAL**, **M19-E2E**, **M20-E2E** и код **AG-02** закрыты.  
2. **M04-DOCX** + **NORM-CUSTOMER** — данные для честных документов.  
3. **SQL-APP-LAYER** и **RABBIT-WORKER** — эксплуатация и пульт.  
4. **UI-ACCEPT-11** — финал по §11 после стабилизации API.  
5. **M18-WEBGL** — базовая сцена готова; редактор зон и печать A4 отдельно. **M01-OFFLINE** — очередь IndexedDB на экранах М01 готова.

## Финальная проверка координатора

- [x] Таблицы backend/frontend синхронизированы с этой страницей (2026-12-14).
- [x] `handoff-frontend.md` и OpenAPI: finish экзамена и `text` у сообщений курса.
- [x] Фронт: `npm run lint:fsd` и `npm run build`. Бэкенд: `make test` — 274 passed. `make acceptance` — 13 passed.
- [x] M19/M20: кабинет и публичные страницы ходят в API через features.
- [x] Краткие Word/Excel M09/M10, disabled-кнопки Word пульта M15, контракт sync M01.
- [x] Живой smoke на `:8002`: `GET /public/billing`, register→trial→M01→org→список аудита, M19 finish, M20 `action=chat`, выгрузки M09/M10. Alembic head **`a1b2c3d4e5f9`** (server default UUID/timestamps).
- [x] M15-WORD: `POST /cockpit/reports/summary-word`, кнопка на вкладке Отчёт. REF-IMPORT-API: каркас admin validate/apply/jobs + демо JSON. Alembic head **`c4d5e6f7a8b0`**. `make test` — **286**, `make acceptance` — **13**.
- [x] M01-OFFLINE: IndexedDB на экранах М01. M18-WEBGL: базовая сцена Three.js. Краткие Word/Excel М06. SQL вынесен из роутеров М09 и М12.
- [x] ADMIN-WAVE2: админ UI чек-листа/СФР/reference-imports, DELETE СФР, SMTP leads. `make test` — **308**, `make acceptance` — **16**.
- [x] NORM-DEMO-PACK (`data/normatives/`), DOCS М03/М18–М21, SQL-APP М08/М10, REF-IMPORT demo `committed_to_target`. `make test` — **319**, `make acceptance` — **19**.
- [ ] Полное ТЗ: файлы заказчика, Rabbit, полный SQL split, редактор M18 — см. [`backend/ostatok-i-istochniki-materialov.md`](backend/ostatok-i-istochniki-materialov.md).