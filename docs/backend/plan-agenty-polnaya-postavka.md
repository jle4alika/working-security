# Backend: план агентов полной поставки

Сквозная координация: [`../plan-agenty-polnaya-postavka.md`](../plan-agenty-polnaya-postavka.md).

**Ветка:** `dev`. Baseline MVP: [`mvp-ostatok-posle-volny.md`](mvp-ostatok-posle-volny.md) (241 тест, 13 acceptance).

## Таблица волн (backend)

| Агент / волна | Тема | Статус | Зависимости |
|---------------|------|--------|-------------|
| **M20-E2E** | `ai-draft`, publish, `POST /public/courses/{token}/messages` (`action=chat`) | **готово** | `OPENAI_API_KEY` / `LLM_API_KEY`; иначе заглушка. Контекст — только `published_steps` |
| **M19-E2E** | start с вопросами, finish, демо-банк `demo_ot` | **готово** | Оценка в `domain/exams/scoring.py`; ответы не уходят клиенту до finish |
| **IMP-TRIAL** | импорт created/updated, trial `FOR UPDATE`, сид форм | **готово** | Job `completed`; приложение Г с диска — NORM |
| **DOCS-M08-12** | Факторы М08, календарь М09, admin risk-levels М10, парсеры М11, нормы М12 | **частично** | Доки `14`–`18`; презентация → application |
| **DOCS-M09-10** | Краткие Word/Excel М09/М10 | **готово** | `POST …/documents/word\|excel`; тесты `test_m09_m10_document_exports.py` |
| **NORM-CUSTOMER** | Admin import приложения Г с диска → `document_templates` | **ожидает** | У-3; файлы заказчика |
| **REF-IMPORT-API** | `POST /admin/reference-imports/{kind}/validate\|apply`, `GET …/jobs/{id}` | **частично** | demo kind → `committed_to_target` в job; `data/normatives/`; целевые таблицы после схем заказчика |
| **NORM-DEMO-PACK** | `data/normatives/` чек-лист 40, ЕТН, опасности, СОУТ, employees, exam | **готово (DEMO)** | не заменяет NORM-CUSTOMER |
| **DOCS-M03-M21** | Excel М03; Word/Excel М18–М21 краткая сводка | **готово** | registry + POST → files |
| **M15-WORD** | `POST /cockpit/reports/summary-word` → files | **готово** | `cockpit.summary_word`; `GET /cockpit/files/{id}` |
| **M04-DOCX** | Разделы из БД, сотни docx, golden ZIP | **ожидает** | [`plan-m04-polnyj-sostav.md`](plan-m04-polnyj-sostav.md) |
| **M01-OFFLINE** | Очередь офлайн-синка, идемпотентность фото | **частично** | серверный sync есть; контракт [`m01-offline-sync-kontrakt.md`](m01-offline-sync-kontrakt.md); IndexedDB — фронт |
| **RABBIT-WORKER** | Cockpit: radar/feed/tasks из событий вне процесса API | **ожидает** | TODO в [`onion-sloi.md`](onion-sloi.md); in-process handlers не трогали |
| **SQL-APP-LAYER** | Use-case + persistence вместо SQL в routers (R-014) | **частично** | пилот `GET /cockpit/feed`; М08 `medical`, М09, М10, М12 без SQL в сценариях сущности |
| AG-02 | `FOR UPDATE` webhook, IP allowlist | **готово (код)** | Боевые ключи ЮKassa — env, см. [`integraciya-yookassa.md`](integraciya-yookassa.md) |
| AG-12 | Employees/departments CRUD, импорт с обновлением | **готово** | `32-spravochniki-formy-import-prilozheniya.md` |
| Публичный каталог | `GET /public/document-forms`, legal seed | **готово** | `test_org_catalog_appendix.py` |
| **ADMIN-WAVE2** | UI чек-листа create/import/DELETE; `DELETE /admin/sfr/activities/{id}`; страница reference-imports; SMTP leads | **готово** | нормативка не добавлялась; apply `committed_to_target: false` |

## Не в scope этой сессии

- Полная приёмка [`34-priemka-backend.md`](34-priemka-backend.md) Postman e2e (R-017).  
- Cookie consent API (`POST /public/consent/cookies`) — по [`30-bezopasnost-i-personalnye-dannye.md`](30-bezopasnost-i-personalnye-dannye.md) опционально; фронт — localStorage.

## Финальная проверка

- [x] `poetry run pytest` / `make test` зелёный после волны агента (**274**). `make acceptance` — **13**.
- [x] `export_openapi.py` при смене контрактов (М09/М10 `documents/word|excel`).
- [x] Alembic head **`a1b2c3d4e5f9`**: server default UUID/timestamps на таблицах без `gen_random_uuid()`.
- [x] Строки статуса в [`../plan-agenty-polnaya-postavka.md`](../plan-agenty-polnaya-postavka.md) обновлены.
- [x] После M15-WORD / REF-IMPORT-API: `make test` — **286** passed, `make acceptance` — **13**, OpenAPI/Postman обновлены; Alembic head **`c4d5e6f7a8b0`**.
- [x] ADMIN-WAVE2: `make test` — **308** passed, `make acceptance` — **16**, OpenAPI/Postman (`admin-wave2` + DELETE СФР).
- [x] NORM-DEMO-PACK / DOCS-M03-M21 / SQL М08+М10: `make test` — **319**, `make acceptance` — **19**, `make lint` OK; OpenAPI/Postman (exports М03, М18–М21).