# Frontend: React и Feature-Sliced Design

**Обязательно:** клиент — **только React** (TypeScript). Другие UI-фреймворки не используются.

Стек качества: **FSD** (слои и правила импортов), **react-icons** (единственный набор иконок), **framer-motion** (анимации с учётом доступности).

Связь с ТЗ: визуал публички — §4; кабинет и модули — §7, приложение Д. Детали модулей — `02-m01-audit.md` … `22-m21-oborudovanie.md`.

---

## 1. Расположение в репозитории

```text
working-security/frontend/
  package.json
  vite.config.ts
  tsconfig.json
  index.html
  src/
    app/              # инициализация приложения
    pages/            # страницы-маршруты (тонкие)
    widgets/          # крупные составные блоки
    features/         # действия пользователя
    entities/         # сущности предметной области
    shared/           # переиспользуемая база
```

Сборка: **Vite**. Минимум **React 18**, **TypeScript** (`strict`).

---

## 2. Слои FSD и правила

| Слой | Назначение | Примеры в продукте |
|------|------------|-------------------|
| **app** | Провайдеры, роутер, глобальные стили, инициализация API-клиента | `App`, `withProviders`, `routes`, тема |
| **pages** | Композиция виджетов под URL; **без** бизнес-логики | `PublicBillingPage`, `CabinetAuditPage` |
| **widgets** | Крупные блоки UI, несколько features | `CabinetShell`, `TariffCardsRow`, `ModuleNav` |
| **features** | Один сценарий / действие | `login`, `org-switch`, `trial-gate`, `cookie-consent` |
| **entities** | Сущность + отображение + локальная модель | `organization`, `employee`, `subscription`, `audit-inspection` |
| **shared** | UI-kit, API, утилиты, конфиг модулей | `Button`, `client`, `moduleCodes` |

### Правила импортов (строго)

1. Слой импортирует **только** из слоёв **ниже** (к `shared`).
2. **Запрещены** импорты «вверх» (например, `entities` → `features`).
3. **Запрещены** прямые импорты между **slices** одного слоя, кроме общих типов через `shared` или публичный API slice (`index.ts` / `public-api.ts`).
4. В **pages** — только сборка; запросы и мутации — в **features** / **entities** (через хуки).
5. Публичная часть и кабинет — разные ветки slices, общее — в `shared`.

Сегменты внутри slice (по FSD): `ui/`, `model/`, `api/`, `lib/`, `config/` — по необходимости, без «божественных» папок.

### Публичный API slice

Каждый slice экспортирует наружу только через `index.ts` (реэкспорт разрешённого). Внутренние файлы не импортируются соседями напрямую.

---

## 3. Маршрутизация и зоны приложения

| Зона | Префикс URL | Слои |
|------|-------------|------|
| Публичная витрина | `/`, `/billing`, `/features/:slug`, legal | `pages/public`, `widgets/public-*`, `features/lead-*` |
| Auth | `/auth/*` | `pages/auth`, `features/auth` |
| Кабинет | `/cabinet/...` | `pages/cabinet`, `widgets/cabinet-shell`, `features/*`, `entities/*` |
| Публичные токены | `/p/audit/:token`, `/p/exam/:token`, … | отдельные `pages/public-token` + `features/public-share` |
| Админ оператора | `/admin/*` | `pages/admin` (изолированно от кабинета) |

Контекст организации: после выбора org — `orgId` в URL или стабильный селектор в `features/org-context` (согласовано с [`../backend/04-organizacii-i-kabinet.md`](../backend/04-organizacii-i-kabinet.md)).

Модули М01–М21: страницы вида `pages/cabinet/audit`, `pages/cabinet/timesheet`, …; доменные виджеты в `widgets/module-*` или в `entities` соответствующего модуля.

Код модулей в `shared/config/modules.ts` (код M01–M21, slug, группа каталога, `isExtended`).

---

## 4. Данные и API

- HTTP: единый клиент в `shared/api` (base URL `/api/v1`, cookie/JWT как в backend).
- Серверное состояние: **TanStack Query** (кэш, инвалидация, фоновое обновление пульта М15).
- Локальный UI-стейт (тема, раскрытие меню): **React state** или лёгкий store в `features`/`app` (без избыточных глобальных сторов).
- Офлайн М01: слой `features/audit-offline-sync` + IndexedDB в `shared/lib` (не ломать FSD: domain-логика в feature, не в `pages`).

Договорённости с backend — в `docs/backend/`; **не** дублировать OpenAPI в frontend-доках.

---

## 5. Иконки: react-icons

**Единственный** источник иконок — пакет [**react-icons**](https://react-icons.github.io/react-icons/).

Правила:

- Импорт **только** из подпакетов (`react-icons/lu`, `react-icons/hi2`, `react-icons/tb`, …), не из корня всего набора.
- Основная семья интерфейса кабинета — **Lucide (lu)** или **Heroicons 2 (hi2)**; публичная витрина — та же семья (консистентность ТЗ §4.2).
- Обёртка `shared/ui/Icon` (размер `sm | md | lg`, `aria-hidden`, опциональный `title` для a11y).
- **Запрещено:** разрозненные SVG-спрайты, другие icon-fonts, случайные файлы `.svg` в features (исключение: логотип заказчика в `shared/assets`).

---

## 6. Анимации: framer-motion

Пакет [**framer-motion**](https://www.framer.com/motion/) — для осмысленного движения, не декора.

| Место | Паттерн |
|-------|---------|
| FAQ витрины (§4.1) | `AnimatePresence` + height для аккордеона |
| Переходы страниц кабинета | лёгкий fade/slide на `pages` (через `shared/ui/PageTransition`) |
| Модалки, drawer org-switcher | spring с умеренной жёсткостью |
| Пульт М15, графики | анимация значений только при смене данных (не при каждом ререндере) |
| Списки с добавлением | `layout` / `LayoutGroup` где уместно |

Обязательно:

- Уважать **`prefers-reduced-motion`**: в `app` провайдер отключает или упрощает анимации (`useReducedMotion`).
- Не анимировать тяжёлые таблицы (М05, СОУТ) целиком — только микровзаимодействия (кнопки, баннеры).
- Без бесконечных loop-анимаций в рабочих формах.

Презентационные компоненты в `shared/ui` могут принимать `motion` props через обёртки, не размазывая `motion.*` по всем entities.

---

## 7. Стили и темы

- **CSS Modules** или **SCSS modules** в `shared/ui` и slice `ui/` (единый подход в проекте; не смешивать с CSS-in-JS для всего дерева).
- Токены дизайна (цвета витрины §4.2: светлый фон, синие CTA, оранжевые расширенные модули) — `shared/styles/tokens.css`.
- Тема кабинета light/dark — `features/theme`, переключатель из ТЗ; публичная тёмная тема — **У** (§4).

Адаптив: mobile-first; критичные модули по ТЗ (аудит, наряды, QR) — проверка breakpoints в приёмке.

---

## 8. Качество кода

- ESLint + Prettier; импорт-sort; правило **eslint-plugin-boundaries** (или аналог) для слоёв FSD — желательно с первого коммита frontend.
- Компоненты: предпочтение функциональным, именованный export в slice.
- Тесты: **Vitest** + **Testing Library** для features и entities; e2e (Playwright) — ключевые сценарии §11.
- Доступность: фокус-ловушки в модалках, подписи полей форм регистрации §5.1, клавиатурная навигация в меню модулей.

---

## 9. Соответствие старым путям в MD модулей

В спецификациях модулей встречаются примеры вида `src/pages/cabinet/...` — при реализации приводить к FSD:

| Упоминание в MD | Целевой слой |
|-----------------|--------------|
| `src/pages/...` | `src/pages/...` (тонкая страница) + `widgets` / `features` |
| `src/features/...` | `src/features/...` |
| `src/app/...` | `src/app/...` |

Новый код **не** складывать в плоский каталог `src/components` без привязки к слою.

---

## 10. Зависимости (минимальный набор)

| Пакет | Назначение |
|-------|------------|
| `react`, `react-dom` | UI |
| `react-router-dom` | Маршруты |
| `@tanstack/react-query` | API-состояние |
| `react-icons` | Иконки |
| `framer-motion` | Анимации |
| `axios` или `fetch` wrapper | HTTP (в `shared/api`) |

Опционально по мере модулей: `react-hook-form` + `zod`, `date-fns`, библиотека таблиц для реестров.

---

## 11. Этапы внедрения

1. Каркас FSD + `app` + `shared/api` + публичная витрина (`product/02`).
2. Auth + кабинет + `CabinetShell` (`product/04`–`05`).
3. Billing gate + навигация 21 модуля (`frontend/01-obolochka`).
4. Модули волнами по [`../00-obshchaya-realizaciya.md`](../00-obshchaya-realizaciya.md) §7.

---

## Финальная проверка

- [ ] Все новые slices соблюдают направление импортов FSD.
- [ ] Иконки только через `react-icons` и `shared/ui/Icon`.
- [ ] Анимации через `framer-motion` с `prefers-reduced-motion`.
- [ ] Нет дублирования контрактов API вне `shared/api` типов из OpenAPI.