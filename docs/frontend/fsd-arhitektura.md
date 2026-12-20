# Архитектура фронтенда: Feature-Sliced Design

Клиент — React + TypeScript (Vite). Слои идут строго вниз:

**app → pages → widgets → features → entities → shared**

Этот файл фиксирует текущее дерево, публичный API слайса и правила импортов. Общий каркас продукта — в [`00-arhitektura-react-fsd.md`](00-arhitektura-react-fsd.md). Контракты HTTP — в [`../backend/handoff-frontend.md`](../backend/handoff-frontend.md): корень **`/api/v1`**, организация в path (`/orgs/{org_id}/…`), а не в заголовке `X-Organization-Id`.

## Целевое дерево

```text
frontend/src/
  main.tsx                 # точка входа: монтирует App
  index.css                # глобальные стили (путь shadcn в components.json)
  app/
    App.tsx                # подключает index.css, провайдеры и роутер
    providers/             # Query, тема, motion
    routes/                # дерево Route; константы URL не здесь
  pages/                   # тонкие экраны под URL
    public/ auth/ cabinet/ admin/ profile/ public-token/
  widgets/                 # крупные блоки: оболочка кабинета, витрина, админ
  features/                # один пользовательский сценарий
  entities/                # сущность + типизированный API-клиент
  shared/
    ui/                    # UI-kit
    api/                   # fetch-клиент, base /api/v1
    config/                # модули M01–M21 и ROUTES
    lib/ model/ hooks/
```

Каталог `src/modules/` — **не слой FSD**. Это временная сборка экранов М05–М09 и М15–М17. Новые экраны туда не класть.

## Публичный API слайса

Снаружи слайс импортируется только из `index.ts`:

```ts
import { useAuditList, CreateAuditDialog } from '@/features/audit-inspection'
import { fetchAudits, type AuditListItem } from '@/entities/audit'
import { ROUTES } from '@/shared/config/routes'
import { apiRequest } from '@/shared/api'
```

Внутренние сегменты (`ui/`, `model/`, `api/`, `hooks/`, `lib/`) видны только файлам того же слайса.

Сегменты `shared` (`ui`, `api`, `config`, `lib`, `model`, `hooks`) — это и есть публичная поверхность shared. Глубокий импорт вроде `@/shared/api/client` допустим, пока бочка `@/shared/api` не реэкспортирует весь клиент. Предпочтение — бочке, если символ в ней уже есть.

Слайсы с `index.ts` закрыты проверкой `npm run lint:fsd`. Пока без бочки (её ещё предстоит добавить): `features/admin`, `features/cabinet-module`, `features/module-access` и большинство `widgets/*`.

## Правила импортов

| Откуда | Куда можно | Куда нельзя |
|--------|------------|-------------|
| app | pages, widgets, features, entities, shared | — |
| pages | widgets, features, entities, shared | app, чужой слайс pages |
| widgets | features, entities, shared | app, pages, другой widget |
| features | entities, shared | app, pages, widgets, другая feature |
| entities | shared | всё, что выше, и другая entity |
| shared | только shared | entities и выше |

Дополнительно:

1. Страница собирает виджеты и фичи. Запрос и мутация живут в feature или entity, не в JSX страницы.
2. Кросс-импорт слайсов одного слоя запрещён. Общие типы — в `shared` или в публичном API своей сущности.
3. Ключи TanStack Query для сущности лежат в `entities/<slice>/model/query-keys.ts`, чтобы две фичи не импортировали друг друга ради одного кэша.
4. Константы URL — `shared/config/routes.ts`. Слой app их реэкспортирует из `app/routes/route-paths.ts` только для совместимости.
5. `pages` → `src/modules` сейчас даёт **предупреждение**, не ошибку. Это долг миграции.

## Имена

| Что | Как |
|-----|-----|
| Слайс | kebab-case: `audit-inspection`, `cabinet-billing`, `public-billing` |
| Компонент | PascalCase, именованный экспорт: `CreateAuditDialog` |
| Хук сценария | `use` + сценарий: `useAuditList`, `useCabinetCheckout` |
| API сущности | глагол + сущность: `fetchAudits`, `createOrganization` |
| Файл | kebab-case: `use-audit-list.ts`, `billing-tariff-card.tsx` |
| Сегмент | только `ui`, `model`, `api`, `hooks`, `lib`, `config` |

## API-клиент

`shared/api/client.ts`: `apiRequest`, база `VITE_API_BASE` или `/api/v1`, заголовок `Authorization: Bearer`. Путь организации — `orgApiPath(orgId, suffix)` → `/orgs/{orgId}/…`.

Сущность не знает о React Query. Фича вызывает функции сущности и кладёт результат в кэш.

Опорные ручки (подробно — handoff):

| Слайс | Вызовы |
|-------|--------|
| `entities/audit` | `GET/POST /orgs/{org_id}/audit`, пункты, план, share, `GET /public/audit-reports/{token}` |
| `entities/organization` | `GET/POST /organizations`, `GET/POST /organizations/active` |
| `entities/subscription` | `/subscription/me`, trial, checkout, activate-pending, `POST /billing/mock/complete/{id}` |
| `entities/public-billing` | `GET /public/billing` |

## Что уже разложено по слоям

**M01 аудит**

- entity: `entities/audit` — типы и клиент `/api/v1`
- feature: `features/audit-inspection` — список, создание, карточка проверки, публичный отчёт
- pages: `pages/cabinet/m01/*`, `pages/public/public-audit-page.tsx` только собирают UI

**Организации и оплата**

- entity: `entities/organization`, `entities/subscription`, `entities/public-billing`
- feature: `features/org-context` (список, активная, создание), `features/cabinet-onboarding` (trial → модуль → организация), `features/cabinet-billing` (checkout, mock, активация)
- pages: `pages/cabinet/onboarding-page.tsx`, `pages/cabinet/cabinet-billing-page.tsx`

**Прочие границы, которые больше не нарушаются**

- URL больше не импортируются из `app` нижними слоями
- `ThemeToggle` живёт в `features/theme`, виджеты его только показывают
- баннер подписки — `shared/ui/subscription-banner` (без знания о виджете оболочки)
- подписи пульта М15 — `entities/cockpit`, не `shared`
- скелет `ModuleItem` для М18–М21 — `shared/model/module-item`, сущности не импортируют друг друга
- глобальные стили подключает `app/App.tsx` (файл `src/index.css` остаётся на месте из-за shadcn)

## Проверка границ

В проекте **oxlint**, не ESLint. Плагина `eslint-plugin-boundaries` нет, dependency-cruiser не подключён.

Правила выполняет `frontend/scripts/check-fsd-boundaries.mjs`:

```bash
cd frontend && npm run lint:fsd
```

`npm run lint` по-прежнему только oxlint. Тестового скрипта в `package.json` нет.

## Следующие шаги: М02–М21

Повторять образец М01: тонкая страница, сценарии в `features/<module>`, HTTP в `entities/<module>/api`, наружу только `index.ts`.

| Модули | Сейчас | Что сделать |
|--------|--------|-------------|
| М02 предписания, М03 инструкции, М04 пакет документов | `pages/cabinet/m02–m04` + entities | Вынести мутации в `features/prescription`, `features/instruction`, `features/document-pack`. Страница оставляет разметку |
| М05–М09 | `src/modules/m05`…`m09`, entities уже есть | Перенести страницы в `pages/cabinet`, куски `modules/*/features` — в `features/`. Удалить импорт `@/modules/…` со страниц |
| М10–М14 | страницы кабинета + entities | То же, что М02: сценарии (выдача СИЗ, СОУТ-импорт, наряд) в features. Общую оболочку доступа завести через `index.ts` у `features/module-access` и `features/cabinet-module` |
| М15–М17 | `src/modules/m15`…`m17` | Разложить пульт, план и СФР по widgets/features/entities. Подписи пульта уже в `entities/cockpit` |
| М18–М21 | страницы + entities с `index.ts` | Создание объекта, экзамен, курс, QR — в отдельные features. Страница не вызывает `create*` напрямую |

После каждой пачки: `npm run lint:fsd` без новых предупреждений `src/modules`, затем `npm run lint` и `npx tsc -b`.
