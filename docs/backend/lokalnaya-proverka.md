# Локальная проверка backend

## Запуск

```bash
cd /home/jle4alika/PycharmProjects/working-security/backend
cp .env.example .env   # при первом запуске
make install-dev
make infra
make migrate   # голова Alembic: e2f3a4b5c6d7
make test
# API: poetry run uvicorn api.app:app --reload --app-dir . --host 0.0.0.0 --port 8000
```

## Демо-учётные записи

Заполняется после `make seed` (см. `tests/seeder.py` и `presentation/v1/dev_seed.py`).

## Протокол ручной проверки (2026-12-10)

| № | Сценарий | Ожидание | Факт | OK |
|---|----------|----------|------|-----|
| 1 | `make migrate` | head `e2f3a4b5c6d7` | + checklist FK / org (см. handoff) | да* |
| 2 | `python -m presentation.v1.seed_catalog` | 5 тарифов, 21 модуль + `document_templates.storage_key` | Catalog seeded | да |
| 3 | `make test` | зелёные | 200 passed | да |
| 3b | `make lint` | black + import-linter | 5 contracts kept | да |
| 4 | `GET /health` | ok | запустить uvicorn и проверить | |
| 5 | `GET /api/v1/public/billing` | 5 тарифов, trial 14 | автотест | да |

Артефакт OpenAPI: `backend/docs/openapi.json` (`poetry run python scripts/export_openapi.py`). Handoff: `docs/backend/handoff-frontend.md`.

### Переменные (дополнительно)

| Переменная | Назначение |
|------------|------------|
| `CAPTCHA_ENABLED` | `true` — заявка `POST /public/leads/connection` требует captcha |
| `CAPTCHA_STUB_TOKEN` | токен-заглушка для dev при включённой captcha |
| `CORS_ORIGINS` | через запятую, напр. `http://localhost:5173` (браузерный фронт без прокси) |
| `EVENTS_ENABLED` | `true` — публикация в Rabbit с fallback in-process; `false` — только in-process |
| `YOOKASSA_SHOP_ID` / `YOOKASSA_SECRET_KEY` | prod checkout + HMAC webhook (пусто = mock, см. `integraciya-yookassa.md`) |

Проверка §11 (smoke): `cd backend && make acceptance` (или `./scripts/run_acceptance_smoke.sh`, **13** тестов, маркер `acceptance`; HMAC + API confirm ЮKassa).

Шаблоны Word (AG-21): после `seed_catalog` перезапустить API; файлы — `backend/templates/app_b/*.docx`; golden — `pytest tests/unit/infrastructure/test_golden_audit_docx.py`.

Проверка AG-03: `period_end` в прошлом → модули 403, свои файлы 200 — `tests/api/test_ag03_privacy_leads_audit.py`. Пульт: `tests/api/test_cockpit_m15.py`.