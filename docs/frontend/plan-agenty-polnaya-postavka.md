# Frontend: план агентов полной поставки

Сквозная координация: [`../plan-agenty-polnaya-postavka.md`](../plan-agenty-polnaya-postavka.md).  
Архитектура FSD: [`00-arhitektura-react-fsd.md`](00-arhitektura-react-fsd.md). Волны 0–8: [`plan-volny-agentov.md`](plan-volny-agentov.md).

**Ветка:** `dev`.

## Таблица волн (frontend)

| Агент / волна | Тема | Статус | Зависимости |
|---------------|------|--------|-------------|
| **M20-E2E** | `/p/course/:token` — чат (история, ввод, отправка), кабинет M20 | **готово** | `features/public-share`, `features/chatbot-courses` |
| **M19-E2E** | `/p/exam/:token` — вопросы, ответы, результат; кабинет с `bank_code` | **готово** | `features/public-share`, `features/exams` |
| **COORD-GAPS** | `/catalog/forms` ← `GET /public/document-forms`; cookie §9.4; подвал | **готово** | `entities/public-document-forms`, `features/cookie-consent` |
| **DOCS-M08-12** | Экраны M08–M12: empty_reason, связи с API | **готово** | M08–M12: краткие Word/Excel, `EmptyStateCard`, gate billing |
| **DOCS-M09-10** | Кнопки краткой выгрузки M09/M10 | **готово** | `entities/vaccination`, `entities/risk-assessment`; список записей M09 |
| **DOCS-M03-M21** | Excel М03; Word/Excel М18–М21 (краткая выгрузка) | **готово** (2026-12-20) | `features/instruction`, `features/plant3d`, `features/exams`, `features/chatbot-courses`, `features/equipment`; `GeneratedFileNote`, образец M08 |
| **M18-WEBGL** | M18 plant3d / WebGL read-model слоёв | **готово** (S/M) | Сцена Three.js, легенда слоёв, empty-state без точек/площадки; редактор зон и печать A4 — вне захода |
| **M01-OFFLINE** | IndexedDB / sync UX M01 | **готово** | очередь `features/audit-offline-sync` + `shared/lib/idb`; `POST …/audits/sync`; статусы включая `skipped` / `conflict_server_kept` |
| **UI-ACCEPT-11** | Матрица протоколов 21/21, §8 сквозные | **черновик** | [`product/ui-accept-11-chernovik.md`](../product/ui-accept-11-chernovik.md); ручной прогон «факт» — в [`product/12-priemka-produkta.md`](../product/12-priemka-produkta.md) |
| Волна 7 | Billing gate, доработки оплаты | **готово** (2026-12-20) | M05–M09: 403 «Модуль недоступен» → баннер и ссылка на `/cabinet/:orgId/billing`. Кабинет: `POST /subscription/upgrade` при `active`, UX trial / expired / pending. Каркас счёта юрлица — ссылка на витрину `#contact`, без нового банковского API. `React.lazy` M18–M21, chunk `three` |
| Cookie / legal | Баннер localStorage; Метрика только при `VITE_YANDEX_METRIKA_ID` | **готово** (2026-12-11) | [`product/10-bezopasnost-i-legal.md`](../product/10-bezopasnost-i-legal.md) |
| **ADMIN-WAVE2** | `/admin/checklist` create/import/DELETE; SFR DELETE; `/admin/reference-imports` | **готово** | API уже был, кроме DELETE СФР |

## Маршруты (публичная витрина)

| Путь | API | Зона FSD |
|------|-----|----------|
| `/catalog/forms`, `/forms` | `GET /public/document-forms` | `pages/public/document-forms-page`, `features/public-document-forms` |
| `/legal` | `GET /public/legal-documents` | `pages/public/legal-documents-page` |
| `/p/exam/:token` | `POST /public/exams/{token}/start`, `…/finish` | `pages/public-token/public-exam-page`, `features/public-share` |
| `/p/course/:token` | `POST /public/courses/{token}/messages` (`action=chat`) | `pages/public-token/public-course-page`, `features/public-share` |

## Финальная проверка

- [x] `npm run lint:fsd` и `npm run build` в `frontend/` после M01-OFFLINE и M18-WEBGL (2026-12-20).
- [x] ADMIN-WAVE2: `npm run lint:fsd` и `npm run build` после экранов чек-листа, СФР и `/admin/reference-imports`.
- [x] Волна 7: `npm run lint:fsd` и `npm run build` после billing gate M05–M09, upgrade UX и lazy M18–M21 (2026-12-20).
- [x] UI-ACCEPT-11 черновик + M18 легенда/empty: `npm run lint:fsd` и `npm run build` (2026-12-20).
- [x] DOCS-M03-M21: `npm run lint:fsd` и `npm run build` после кнопок выгрузки М03/М18–М21 (2026-12-20).
- [x] Сверка с [`backend/handoff-frontend.md`](../backend/handoff-frontend.md): экзамен finish, чат `action=chat`.
- [x] M15: `POST /cockpit/reports/summary-word` есть в API и handoff; кнопка «Скачать Word» вызывает её. Публичная ссылка руководителю по-прежнему disabled — ручки нет.
- [x] UI-ACCEPT-11: черновик протоколов 21/21 и §8 в `product/ui-accept-11-chernovik.md` (2026-12-20).
- [ ] Регресс cookie/legal после релиза витрины (§11).