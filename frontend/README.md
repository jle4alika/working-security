# Frontend (УРСОТ)

Каркас React 18 + Vite + TypeScript (strict), FSD, shadcn/ui, TanStack Query.

## Требования

- Node.js 20+
- Backend на `http://127.0.0.1:8000` для прокси `/api` (см. `docs/backend/lokalnaya-proverka.md`)

## Установка и запуск

```bash
cd frontend
npm install
cp .env.example .env
npm run dev
```

Приложение: [http://localhost:5173](http://localhost:5173)

## Сборка

```bash
npm run build
npm run preview
```

## Структура (FSD)

- `src/app` — провайдеры, роутер (`routes/app-routes.tsx`)
- `src/pages` — страницы-заглушки маршрутов
- `src/widgets`, `src/features`, `src/entities` — слои для следующих волн
- `src/shared` — UI-kit (`shared/ui`), API (`shared/api/client.ts`), конфиг модулей

## API

`VITE_API_BASE` (по умолчанию `/api/v1`). JWT в `sessionStorage` (`ws_access_token`).

План волн агентов: `docs/frontend/plan-volny-agentov.md`