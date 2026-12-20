# Интеграция ЮKassa

**Связано:** `05-billing-tarify-podpiska.md`, `29-integracii-vneshnie.md`, R-016, AG-02.

## Переменные окружения

| Переменная | Назначение |
|------------|------------|
| `PAYMENT_MOCK_ENABLED` | `true` — dev/mock; `false` — боевой API |
| `YOOKASSA_SHOP_ID` | Идентификатор магазина |
| `YOOKASSA_SECRET_KEY` | Секретный ключ API и HMAC webhook |
| `PAYMENT_RETURN_URL` | Redirect после оплаты (страница фронта) |
| `YOOKASSA_WEBHOOK_IP_ALLOWLIST_ENABLED` | `true` — отклонять webhook не с IP ЮKassa (prod); в dev обычно `false` |
| `TRUST_PROXY_HEADERS` | `true` за nginx — для IP allowlist и rate limit брать `X-Forwarded-For` |

См. `backend/.env.example`.

## Mock vs prod (пути в коде)

| Режим | Условие | Checkout | Завершение оплаты | Webhook |
|-------|---------|----------|-------------------|---------|
| **Mock (dev)** | `PAYMENT_MOCK_ENABLED=true`, `YOOKASSA_SHOP_ID` пустой | `POST /api/v1/subscription/checkout` → `payment_url` + `mock_complete_url` | `POST /api/v1/billing/mock/complete/{payment_id}` (только авторизованный владелец платежа) | `POST /api/v1/billing/yookassa/webhook` — проверка подписи **не** требуется (достаточно непустого JSON) |
| **Prod** | `PAYMENT_MOCK_ENABLED=false`, заданы `YOOKASSA_SHOP_ID` + `YOOKASSA_SECRET_KEY` | `YooKassaClient.create_payment` → redirect ЮKassa | Статус приходит уведомлением | `POST /api/v1/billing/yookassa/webhook` — **обязателен** HMAC-SHA256 тела в `X-Yookassa-Signature` или `X-Content-HMAC` (`hex` или `sha256=<hex>`) |

Фабрика шлюза: `backend/api/infrastructure/payments/factory.py` — при выключенном mock без `YOOKASSA_*` checkout вернёт ошибку «Реальная оплата не настроена».

Идемпотентность обработки (mock complete и webhook): `BillingApplication` блокирует строку платежа `SELECT … FOR UPDATE` по `external_id`; повторный `payment.succeeded` → `already_completed`, без второго `subscription.activated` и без сдвига периода.

## Код

- Порт: `backend/api/common/ports/payments.py` (`AbstractPaymentGateway`).
- Клиент: `backend/api/infrastructure/payments/yookassa_client.py` (create payment, get status).
- Подпись webhook: `backend/api/infrastructure/payments/webhook_verify.py` (`verify_yookassa_webhook`, `yookassa_webhook_signature` для тестов/интеграции).
- IP allowlist (опционально в API): `backend/api/infrastructure/payments/webhook_ip_allowlist.py` — дублирует ingress; см. `YOOKASSA_WEBHOOK_IP_ALLOWLIST_ENABLED`.
- Сверка с API: `backend/api/infrastructure/payments/webhook_payment_confirm.py` (`confirm_yookassa_webhook_with_api`).
- Use-cases: `backend/api/domains/ot/infrastructure/persistence/billing.py` (`BillingApplication`).
- Роутер: `backend/api/presentation/v1/billing/routers.py`.
- Событие после активации: очередь `fastapi.subscription.activated` (RabbitMQ).

### Проверка подлинности (prod)

1. **HMAC приложения** (реализовано): секрет = `YOOKASSA_SECRET_KEY`, тело запроса — сырой JSON bytes.
2. **IP allowlist**: на ingress (рекомендуется) и/или в API при `YOOKASSA_WEBHOOK_IP_ALLOWLIST_ENABLED=true` — диапазоны в `webhook_ip_allowlist.py` (актуализировать по документации ЮKassa).
3. **Сверка статуса** (включено при prod): при заданных `YOOKASSA_*` и `PAYMENT_MOCK_ENABLED=false` после HMAC вызывается `GET /v3/payments/{id}` (`YooKassaClient.get_payment`); расхождение `status` → 400, платёж в БД не меняется. См. `webhook_payment_confirm.py`.
4. **Идемпотентность succeeded** (реализовано): `FOR UPDATE` на `payments` в `billing.py` — параллельные или повторные webhook не удваивают период и событие активации.

## Включение prod

1. В личном кабинете ЮKassa: включить HTTP-уведомления.
2. **Webhook URL:** `https://<домен>/api/v1/billing/yookassa/webhook` (публичный HTTPS, без auth cookie).
3. В `.env` prod: `PAYMENT_MOCK_ENABLED=false`, задать `YOOKASSA_*`, `PAYMENT_RETURN_URL` на боевой фронт.
4. Nginx/ingress: пробросить путь webhook; allowlist IP ЮKassa; при терминации TLS на балансировщике подпись считается по телу, которое видит API.
5. Убедиться, что RabbitMQ доступен API (событие `subscription.activated`).
6. Smoke: checkout → оплата тестовой картой → подписанный webhook → `pending_activation` / активация по сценарию trial (`activate-pending`).
7. По желанию: `YOOKASSA_WEBHOOK_IP_ALLOWLIST_ENABLED=true` и `TRUST_PROXY_HEADERS=true` на API за nginx.

### Чеклист перед live

- [ ] `PAYMENT_MOCK_ENABLED=false`, секреты ЮKassa в vault, не в git
- [ ] Webhook URL в ЛК ЮKassa совпадает с публичным HTTPS API
- [ ] HMAC проверен (тестовое уведомление или staging)
- [ ] Ingress allowlist IP ЮKassa **или** `YOOKASSA_WEBHOOK_IP_ALLOWLIST_ENABLED=true`
- [ ] `TRUST_PROXY_HEADERS=true`, если TLS терминируется на балансировщике
- [ ] RabbitMQ и consumer очереди `fastapi.subscription.activated`
- [ ] Мониторинг 4xx на `/api/v1/billing/yookassa/webhook`

## Dev (mock)

- `PAYMENT_MOCK_ENABLED=true`, `YOOKASSA_SHOP_ID` не задавать (или оставить пустым).
- `POST /api/v1/subscription/checkout` → `payment_url` и `mock_complete_url`
- `POST /api/v1/billing/mock/complete/{payment_id}` имитирует успешную оплату

## Чеклист DevOps

- [ ] Секреты в vault/k8s secret, не в git
- [ ] Webhook URL в ЮKassa
- [ ] TLS на публичном endpoint
- [ ] Логи API без полного тела карты (ЮKassa не шлёт PAN в webhook)
- [ ] Мониторинг 4xx/5xx на `/billing/yookassa/webhook`
- [ ] Очередь `fastapi.subscription.activated` объявлена у consumer (инвалидация кэша доступа)

## Фронт

- Checkout: `POST /api/v1/subscription/checkout` → редирект на `payment_url`
- После trial-оплаты: `POST /api/v1/subscription/activate-pending`
- Статус: `GET /api/v1/subscription/me`

## Приёмка / CI

- Smoke §11: `backend/scripts/run_acceptance_smoke.sh` (`pytest -m acceptance`).
- Сценарии оплаты и trial: `tests/api/test_acceptance_section11.py`, `test_trial_billing.py`.