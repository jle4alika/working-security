# MVP handoff: backend → UI (сверка ТЗ §4–§11)

**Ветка:** `dev` · **Дата сверки:** 2026-12-11  
**Контракт API:** [`handoff-frontend.md`](./handoff-frontend.md) · **OpenAPI:** `backend/docs/openapi.json` (~185 path × method)

**Сводная готовность API для MVP-интеграции фронта:** **~72%** (скелет и ключевые сценарии; полная глубина §7.1 / приложения А–Г — нет). Детали этапов — [`zhurnal-realizacii.md`](./zhurnal-realizacii.md).

---

## Быстрый старт (локально)

```bash
cd /home/jle4alika/PycharmProjects/working-security/backend
cp .env.example .env
make install-dev
make infra
make migrate                    # head: e2f3a4b5c6d7
poetry run python -m presentation.v1.seed_catalog
make test                       # 200 passed (baseline)
make acceptance                 # pytest -m acceptance, 13 тестов §11
poetry run uvicorn api.app:app --reload --app-dir . --host 0.0.0.0 --port 8000
```

| Проверка | Команда | Ожидание |
|----------|---------|----------|
| Health | `curl -s http://localhost:8000/health` | `{"status":"ok"}` (или эквивалент) |
| Витрина | `curl -s http://localhost:8000/api/v1/public/billing` | 5 тарифов, 21 модуль, trial 14 |
| Swagger | браузер `/api/docs` | схема совпадает с `openapi.json` |
| §11 smoke | `make acceptance` | 13 passed |
| Линт | `make lint` | black + import-linter |

Подробный протокол: [`lokalnaya-proverka.md`](./lokalnaya-proverka.md).

---

## Seed и демо-данные

| Шаг | Команда / действие | Что появляется в БД |
|-----|-------------------|---------------------|
| 1 | `make migrate` | схема до head, FK org, чек-лист М01 ↔ редакции |
| 2 | `poetry run python -m presentation.v1.seed_catalog` | 5 тарифов, 21 модуль, `document_templates`, редакции приложения Б, `LEGAL_DOCUMENT_VERSIONS`, deliverables М04 |
| 3 | Старт API | `bootstrap_db_templates` подтягивает `storage_key` шаблонов из БД |
| 4 | (опц.) суперпользователь | создать вручную / через тестовый сидер — для `/admin/*` |
| 5 | (опц.) `POST /admin/demo-pack/app-d/import` | демо-пакет приложения Д (`app_d_demo.json`) |
| 6 | (опц.) `POST /admin/audit-checklist/import` или import/file | пункты чек-листа М01 (приложение А) |

Идемпотентность: повторный `seed_catalog` не дублирует тарифы; дописывает шаблоны и юр. версии. Файлы Word: `backend/templates/app_b/*.docx`.

---

## Переменные окружения (UI / приёмка)

Минимум для интеграции фронта на `localhost`:

| Переменная | Dev-значение | Назначение для UI |
|------------|--------------|-------------------|
| `CORS_ORIGINS` | `http://localhost:5173,http://localhost:3000` | браузерный SPA без прокси |
| `PAYMENT_MOCK_ENABLED` | `true` | checkout + `mock_complete_url`, без ЮKassa |
| `PAYMENT_RETURN_URL` | `http://localhost:3000/billing/return` | redirect после оплаты |
| `CAPTCHA_ENABLED` | `false` | заявки/leads без captcha |
| `CAPTCHA_STUB_TOKEN` | `test-captcha-ok` | если captcha включена |
| `REGISTRATION_REQUIRED_CONSENTS` | `policy,offer` | обязательные slug согласий при регистрации |
| `JWT_SECRET_KEY` | свой в dev | JWT login |
| `FILE_STORAGE_PATH` | `./storage/files` | скачивание `GET …/files/{id}` |
| `EVENTS_ENABLED` | `true` / `false` | Rabbit + fallback; для UI не критично |
| `LLM_STUB_MARK_RESPONSES` | `true` | черновики М20 без внешнего LLM |

Prod / биллинг (когда UI подключает реальную оплату):

| `YOOKASSA_SHOP_ID`, `YOOKASSA_SECRET_KEY` | HMAC webhook + API confirm |
| `PAYMENT_MOCK_ENABLED=false` | live checkout |

Полный список: `backend/.env.example`. ЮKassa: [`integraciya-yookassa.md`](./integraciya-yookassa.md).

---

## Сверка с ТЗ §4–§11 (готово для UI MVP)

Легенда: **Г** — API готов для экранов MVP; **Ч** — частично (заглушки, без полного §7); **Н** — в основном вне backend / ждёт фронт или данные заказчика.

### §4 Публичная витрина

| Требование ТЗ | Документ | Backend | UI |
|---------------|----------|---------|-----|
| Тарифы, 5 групп, 21 модуль, месяц/год | `product/02`, `backend/02` | **Г** `GET /public/billing` | витрина |
| Страницы модулей | `product/03` | **Ч** `GET /public/modules/{code}` (неизвестный код — 200 + detail) | маршруты |
| FAQ в ответе billing | `02` | **Г** | блок FAQ |
| Юр. документы, формы | `product/10`, `backend/30` | **Г** `GET /public/legal-documents`, `/public/document-forms` (после seed) | страницы legal |
| Заявки connection / спецтариф | `product/08` | **Г** `POST /public/leads/*`, captcha stub | формы |

### §5 Учётная запись и кабинет

| Требование | Документ | Backend | UI |
|------------|----------|---------|-----|
| Регистрация, согласия, captcha stub | `product/04`, `backend/03` | **Ч** `POST /auth/register` | формы |
| JWT / cookie login | `03` | **Г** | сессия |
| Восстановление пароля | `04` | **Ч** SMTP off в dev | flow |
| Организации, active org | `product/05`, `backend/04` | **Г** path `orgs/{org_id}`, active | контекст |
| Реквизиты org + schema | `04` | **Г** `details`, ИНН/КПП валидация | карточка org |
| Профиль, ПДн | `06`, `backend/30` | **Ч** `/profile/*`, `/privacy/*` | настройки |

### §6 Тарифы, trial, оплата

| Требование | Документ | Backend | UI |
|------------|----------|---------|-----|
| Trial 14 дней, выбор 1 модуля + M05 + M15 | `product/07`, `backend/05` | **Г** + smoke §11 | онбординг |
| Checkout mock / ЮKassa | `07`, `integraciya-yookassa` | **Г** mock; prod при env | оплата |
| `pending_activation` → `activate-pending` | `handoff-frontend` | **Г** | «ожидание тарифа» |
| Лимиты org по тарифу | `07` | **Ч** без `FOR UPDATE` при гонке | предупреждение UI |
| Gates M18–M21 | `07` | **Г** | скрытие меню |

### §7 Модули М01–М21

| Зона | Backend для MVP | Примечание |
|------|-----------------|------------|
| М01–М04 | **Ч–Г** | М01 углублён; Word/async jobs; М04 ZIP этап 1 |
| М05–М12 | **Ч** | CRUD + ключевые ручки (табель, СОУТ import, СИЗ) |
| М13–М17 | **Ч** | этапы, наряды, план, СФР — без полных Word/Excel §7 |
| М18–М21 | **Ч** | публичные токены, QR, слои 3D — задел |
| Оболочка §7.1 | **Н** | React FSD — [`frontend/01`](../frontend/01-obolochka-i-komplektnost.md) |

Таблица ручек: [`handoff-frontend.md`](./handoff-frontend.md). Gaps: [`audit-dorabotki.md`](./audit-dorabotki.md).

### §8 Связи данных

| Сценарий | Backend | Автотест |
|----------|---------|----------|
| Табель → допуск к обучению | **Г** `TimesheetQueryPort` | `test_cross_module_flows.py` |
| Импорт работников (ЗУП stub) | **Ч** job + CSV parser | `test_employee_import_m05.py` |
| СОУТ import + ФГИС XML | **Ч** | `test_*_m11`, fixtures |
| События incident / work_permit | **Ч** `EVENTS_ENABLED` | `test_domain_publisher.py` |
| Полные массовые сценарии §11 | **Н** | частично вручную |

Продуктовый вид: [`product/09`](../product/09-svyazi-dannyh-produkt.md).

### §9 Безопасность и legal

| Тема | Backend | UI |
|------|---------|-----|
| Изоляция org / owner → 403 | **Г** P0 + acceptance | guards |
| Модуль не в подписке → 403 | **Г** | entitlements |
| Истечение периода → 403 модуль, свои files | **Г** AG-03 | paywall |
| Публичные ссылки (аудит, exam, equipment) | **Ч** | ограниченный набор полей |
| Cookie / Метрика | **Н** | `product/10` |

### §10 Админ и справочники

| Тема | Backend | UI |
|------|---------|-----|
| Заявки, статусы | **Ч** `PATCH /admin/leads/*` | админка |
| Чек-лист М01 import | **Г** | форма import |
| Редакции, demo-pack Д | **Г** | оператор |
| Полный корпус приложений А–Г с диска заказчика | **Н** | после MVP |

Документы: [`backend/31`](./31-admin-operacii.md), [`backend/32`](./32-spravochniki-formy-import-prilozheniya.md).

### §11 Приёмка

| Канал | Статус | Как запустить |
|-------|--------|---------------|
| Авто §11 (subset) | **Г** 13 тестов | `make acceptance` |
| Полный протокол UI + 21 модуль | **Н** | [`product/12`](../product/12-priemka-produkta.md) |
| Backend матрица | **Ч** | [`34-priemka-backend.md`](./34-priemka-backend.md) |
| Postman скелет | **Ч** | `docs/postman-collection.json` + скрипт ниже |

---

## Smoke и приёмка (команды)

```bash
# из backend/
make acceptance
# эквивалент:
./scripts/run_acceptance_smoke.sh

# весь regression:
make test

# обновить OpenAPI и Postman-скелет:
poetry run python scripts/export_openapi.py
poetry run python scripts/export_postman_from_openapi.py
```

Postman: импорт `docs/postman-collection.json` (v2.1). Папка **openapi-skeleton** — автоген из путей; ручные сценарии (auth, webhook, импорты) — в корневых папках коллекции.

Git-native v3: `backend/postman/collections/working-security-api/`.

---

## Артефакты для UI-команды

| Файл | Назначение |
|------|------------|
| [`mvp-handoff-checklist.md`](./mvp-handoff-checklist.md) | этот чеклист |
| [`handoff-frontend.md`](./handoff-frontend.md) | онбординг, ошибки, таблица модулей |
| [`karta-openapi.md`](./karta-openapi.md) | карта ручек |
| [`../postman-collection.json`](../postman-collection.json) | Postman |
| [`../product/12-priemka-produkta.md`](../product/12-priemka-produkta.md) | продуктовая приёмка §11 |

---

## Финальная проверка handoff

- [ ] `make migrate` + `seed_catalog` на чистой БД
- [ ] `make test` и `make acceptance` зелёные
- [ ] `CORS_ORIGINS` содержит origin фронта
- [ ] Пройден онбординг из `handoff-frontend` (register → trial → org → один модуль)
- [ ] Открытые **У** не помечены как «готово» без решения заказчика
- [ ] После изменений API: `export_openapi.py` + `export_postman_from_openapi.py`

*Следующий срез: [`mvp-ostatok-posle-volny.md`](./mvp-ostatok-posle-volny.md), реестр R-001…R-018.*