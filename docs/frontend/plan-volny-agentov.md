# План волн frontend (агенты)

Координация параллельной разработки. **Волна 0** — общий каркас; дальше агенты **добавляют** файлы в свои зоны, не перезаписывая целиком `src/app/App.tsx` и базовый роутер.

## Правила для всех волн

| Зона | Можно | Нельзя |
|------|--------|--------|
| Роутинг | Новые `Route` в `src/app/routes/app-routes.tsx` или отдельный `src/app/routes/*.routes.tsx`, подключённый из `app-routes.tsx` | Удалять существующие заглушки волн 0 без согласования |
| `src/app/providers/*` | Расширять провайдеры точечно | Ломать `QueryProvider`, `ThemeProvider`, `apiRequest` |
| `src/shared/api/client.ts` | Добавлять хелперы рядом (`shared/api/*.ts`) | Менять контракт Bearer / 401 без причины |
| UI-kit | `npx shadcn@latest add …` → `src/shared/ui` | Дублировать примитивы в `pages` |

Константы путей: `src/app/routes/route-paths.ts`.  
Каталог модулей: `src/shared/config/modules.ts` (только дополнять метаданными, не ломать коды M01–M21).

## Таблица волн

| Волна | Статус | Цель | Границы файлов / каталогов |
|-------|--------|------|------------------------------|
| **0** | **готово** | Vite, FSD, shadcn, роутер-заглушки, API-клиент, TanStack Query, тема, proxy | `frontend/package.json`, `vite.config.ts`, `src/app/**`, `src/shared/**`, `src/pages/**` (только заглушки), пустые `widgets/features/entities` |
| **1** | **готово** | Публичная витрина §4.1–4.2 (`/`, `/billing`, `/features/:code`); legal/cookie — волна 1+ | `src/pages/public/**`, `src/widgets/public-*`, `src/features/public-*`, `src/features/lead-submit`, `src/entities/public-*` |
| **2** | **готово** | Auth, онбординг, `CabinetShell`, оплата mock, заглушки M01–M21 | `src/pages/auth/**`, `src/pages/cabinet/**`, `src/features/auth/**`, `src/features/org-context/**`, `src/features/subscription/**`, `src/entities/user/**`, `src/entities/organization/**`, `src/entities/subscription/**`, `src/widgets/cabinet-shell/**`, `src/widgets/module-nav/**`, `src/widgets/auth/**` |
| **3** | **готово** | Кабинет: **M01–M04** (списки, карточки, документы, публичный аудит), gate **403** → billing на экранах модулей | `src/pages/cabinet/m01-*` … `m04-*`, `src/entities/audit|prescription|instruction|document-pack/**`, `src/features/module-screen/**`, `src/pages/public/public-audit-page.tsx`, вложенные `Route` в `app-routes.tsx` |
| **4** | **готово** | Кабинет: **M05–M09** (реестр работников, программы/стажировки, табель Т-13, медкампании, прививки) | `src/modules/m05` … `m09`, `src/entities/employee|department|curriculum|timesheet|medical|vaccination/**`, `src/app/routes/cabinet-m05-m09.routes.tsx`, `src/shared/ui/query-state.tsx` |
| **5** | **готово (M10–M14)** | Кабинет: профриски, СОУТ (импорт/ФГИС), СИЗ (ЕТН/просрочки), происшествия (Word/Excel), наряды (validation/issue/документы) | `src/pages/cabinet/m10-risks-page.tsx` … `m14-work-permits-page.tsx`, `src/entities/risk-assessment|sout|ppe|incident|work-permit/**`, `src/features/cabinet-module/**`, `src/shared/api/org-path.ts`, `file-download.ts`; `Route` `m10`…`m14` в `app-routes.tsx` |
| **6** | **готово (M15–M17)** | Пульт **M15** (`GET /cockpit/*`), план **M16** (год/collect/budget/0,2% ФОТ, Word/Excel), СФР **M17** (кейсы, переносы, лимит, disclaimer, Word/Excel); UI: «Нет данных» / `empty_reason`, без фиктивных нулей | `src/modules/m15/**` … `m17/**`, `entities/cockpit|ot-plan|sfr`, `pages/cabinet/m15-cockpit-page.tsx` … `m17-sfr-page.tsx`, `Route` `m15`…`m17` |
| **7** | **готово** | Billing gate M05–M09 (`ModuleAccessGate` → `/cabinet/:orgId/billing`); кабинет оплаты: `POST /subscription/upgrade`, явные состояния trial / expired / pending; `React.lazy` для M18–M21; отдельный chunk `three` | `widgets/employee-registry`, `training-programs`, `timesheet-calendar`, `medical-campaigns`, `vaccination-calendar`; `pages/cabinet/cabinet-billing-page.tsx`; `pages/cabinet/module-stub-page.tsx`; `vite.config.ts` |
| **7b** | **готово** | Расширенные **M18–M21**, публичные токены `/p/exam`, `/p/course`, `/p/equipment` | `docs/frontend/19-m18-*` … `22-m21-*`, `src/pages/public-token/**`, `src/pages/cabinet/m18-*` … `m21-*` |
| **8** | **готово** | Админка **`/admin/*`**, профиль/ПДн **`/profile`**, **`/cabinet/:orgId/profile`**, каталог **`/legal`** | `src/pages/admin/**`, `src/pages/profile/**`, `src/widgets/admin-shell/**`, `src/features/admin/**`, `src/entities/admin/**`, `src/entities/privacy/**`, `src/pages/public/legal-documents-page.tsx`; OpenAPI `31`, `30`; без правок landing и M01–M21 |

## После каждой волны

- `npm run build` в `frontend/`
- Сверка с `docs/backend/handoff-frontend.md`
- Обновить строку «Статус» в этой таблице

## Заглушки модулей (волна 2, не трогать shell)

Волны 5–7 заменяют **только** страницу `ModuleStubPage` или выносят свой `Route` **внутрь** `CabinetShell`, не меняя sidebar:

| Маршрут | Замена в волне |
|---------|----------------|
| `/cabinet/:orgId/m01` … `/cabinet/:orgId/m21` | Соответственно M01…M21 в волнах 5–7 |

Также: `/cabinet/start` (онбординг), `/cabinet/:orgId` (обзор), `/cabinet/:orgId/billing` (оплата).

## Финальная проверка (волна 0)

- [x] `npm run build` проходит
- [x] Маршруты-заглушки с текстом «скоро»
- [x] FSD-каталоги и `shared/api/client.ts`
- [x] `MODULE_DEFINITIONS` M01–M21, 5 групп §4.1