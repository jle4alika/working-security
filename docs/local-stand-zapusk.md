# Локальный стенд (без автозапуска)

Краткая шпаргалка: подготовить окружение на хосте. Сервисы **не** поднимаются этим документом — только команды для ручного запуска.

## Что нужно заранее

- **PostgreSQL** на `localhost:5433` (типично: `make infra` в `backend/` поднимает Postgres в Docker с портом из `POSTGRES_PUBLISHED_PORT`; альтернатива — свой инстанс на 5433).
- **Poetry** (Python 3.11+), зависимости backend.
- **Node.js** (LTS) и npm для frontend.

## Переменные окружения

### Backend (`backend/.env`)

```bash
cd backend
cp .env.example .env
```

Обязательно проверить в `.env`:

| Переменная | Значение для локали |
|------------|---------------------|
| `DB_PORT` | `5433` (если Postgres с `POSTGRES_PUBLISHED_PORT=5433`) |
| `PAYMENT_MOCK_ENABLED` | `true` |
| `CORS_ORIGINS` | `http://localhost:5173,http://127.0.0.1:5173` (плюс при необходимости `http://localhost:3000`) |

Остальное — по умолчанию из `.env.example` (`JWT_SECRET_KEY` сменить для prod).

### Frontend (`frontend/.env`)

```bash
cd frontend
cp .env.example .env
```

- `VITE_API_BASE=/api/v1` — запросы идут через dev-proxy Vite.
- Если backend слушает не 8000: перед `npm run dev` задать  
  `VITE_DEV_API_TARGET=http://127.0.0.1:8001` (см. `frontend/vite.config.ts`).

## Backend: зависимости, миграции, тесты

```bash
cd backend
poetry install          # или: make install-dev
make migrate
make test
```

Инфраструктура (Postgres, Redis, RabbitMQ) **при необходимости**, отдельно:

```bash
make infra              # docker compose, порт Postgres 5433 по умолчанию
# остановка: make infra-down
```

## API на хосте

Порт **8000** по умолчанию. Если занят — **8001** и тот же порт в `VITE_DEV_API_TARGET` для фронта.

```bash
cd backend
poetry run uvicorn api.app:app --reload --app-dir . --host 0.0.0.0 --port 8000
# альтернатива: --port 8001
```

Проверка: `GET http://127.0.0.1:8000/health`.

## Frontend

```bash
cd frontend
npm ci
npm run dev
```

UI: обычно `http://localhost:5173` или `http://127.0.0.1:5173`. Proxy `/api/v1` → `VITE_DEV_API_TARGET` (по умолчанию `http://127.0.0.1:8000`).

## Демо-нормативы

Импорт и состав файлов: [`data/normatives/README.md`](../data/normatives/README.md).

## См. также

- Backend подробнее: [`docs/backend/lokalnaya-proverka.md`](backend/lokalnaya-proverka.md)
- Handoff API ↔ frontend: [`docs/backend/handoff-frontend.md`](backend/handoff-frontend.md)