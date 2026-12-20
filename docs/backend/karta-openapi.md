# Карта API `/api/v1`

OpenAPI: `/api/openapi.json` (после запуска API).

| Префикс | Готовность | Документ |
|---------|------------|----------|
| `/public/*` | | `02-publiknye-dannye-vitrina.md` |
| `/auth/*`, `/users/*` | шаблон | `03-autentifikaciya-i-profili.md` |
| `/organizations` | | `04-organizacii-i-kabinet.md` |
| `/subscription`, `/billing` | checkout, webhook ЮKassa, mock complete | `05-billing-tarify-podpiska.md`, `integraciya-yookassa.md` |
| `/public/leads` | SMTP-уведомление оператора после создания | `06-zayavki-i-specialnyj-tarif.md` |
| `/orgs/{org_id}/*` | М01–М21; enriched М13–М17 (см. handoff) | `07`–`27` |
| `/admin/*` | чек-лист CRUD/import/DELETE, SFR DELETE, demo-pack Д, `reference-imports` validate/apply/jobs | `31-admin-operacii.md`, `32-spravochniki-formy-import-prilozheniya.md` |
| `/cockpit` | М15; `POST /reports/summary-word`; `POST /orgs/{org_id}/share`; `GET /public/cockpit-reports/{token}` | `21-modul-m15-pult.md` |

Артефакт: `backend/docs/openapi.json` (обновлять `poetry run python scripts/export_openapi.py`; М06–М17 — `documents/word|excel`). Handoff UI: `handoff-frontend.md`.