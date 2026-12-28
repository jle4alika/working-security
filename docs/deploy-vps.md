# Деплой на VPS (Docker prod)

Публичный IP и секреты **не** хранить в git. На сервере: `/opt/working-security`, ветка `dev`.

## Требования сервера

- Linux, Docker + Compose plugin
- Node.js LTS (сборка `frontend/dist` на сервере или локально с rsync)
- Минимум **4 vCPU / 8 ГБ RAM** для полного стека (Postgres, Redis, RabbitMQ, API, Celery, nginx, мониторинг)

## Переменные `backend/.env` (prod)

Скопировать из `.env.example` и задать:

| Переменная | Пример |
|------------|--------|
| `ENVIRONMENT` | `production` |
| `JWT_SECRET_KEY` | `openssl rand -hex 32` |
| `DB_PASS`, `RMQ_PASS` | случайные строки |
| `CORS_ORIGINS` | `http://<IP_или_домен>` |
| `TRUST_PROXY_HEADERS` | `true` |
| `REDIS_OPTIONAL` | `false` |
| `DB_USE_PGBOUNCER` | `true` (в compose.prod уже в env сервисов) |
| `DB_MIGRATE_ON_STARTUP` | `true` |
| `POSTGRES_IMAGE` | `pgvector/pgvector:pg16` |
| `PAYMENT_MOCK_ENABLED` | `true` до подключения ЮKassa |
| `PAYMENT_RETURN_URL` | `http://<хост>/cabinet/billing` |
| `GRAFANA_ADMIN_PASSWORD` | сменить с `admin` |
| `COMPOSE_PROFILES` | `celery` (для генерации документов) |

## Команды

```bash
git clone -b dev https://github.com/jle4alika/working-security.git /opt/working-security
cd /opt/working-security/frontend && npm ci && npm run build
cd /opt/working-security/backend
# создать .env
COMPOSE_PROFILES=celery docker compose --env-file .env -f deploy/compose.prod.yml up --build -d
docker compose --env-file .env -f deploy/compose.prod.yml exec -T api python -m presentation.v1.seed_catalog
```

Проверка: `http://<хост>/`, `http://<хост>/health`, регистрация в UI.

### Пересборка / пересоздание API

После `up --build` или `up --force-recreate` только для сервиса `api` nginx может держать **старый IP** upstream (`api:8000`) и отдавать **502** до перезапуска:

```bash
cd /opt/working-security/backend
docker compose --env-file .env -f deploy/compose.prod.yml up --build -d --force-recreate api
docker compose --env-file .env -f deploy/compose.prod.yml restart nginx
```

## Безопасность

- Отключить вход по паролю root, добавить SSH-ключи.
- Закрыть порты БД снаружи (в prod Postgres только `127.0.0.1` на хосте).
- HTTPS — отдельно (certbot / reverse proxy), затем обновить `CORS_ORIGINS` и `PAYMENT_RETURN_URL`.