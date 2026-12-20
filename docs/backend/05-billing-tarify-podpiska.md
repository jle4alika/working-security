# Тарифы, пробный период, оплата ЮKassa

**ТЗ:** §6.1–6.3, §5.3, §11 (оплата, лимиты, окончание срока).

## Домен `domains/billing`

### Сущности

- `Subscription` — user_id, tariff_code, status (trial, active, expired, pending_activation), period_start/end, billing_period (month/year).
- `TrialEntitlement` — 14 календарных дней, выбранная «одна функция» (код модуля), сохранённые данные при конверсии.
- `Payment` — external_id ЮKassa, amount, status, receipt_email.
- `PendingTariffPurchase` — куплено во время trial, ждёт ручного включения в «Моей подписке».

### Матрица тарифов

Хранить как `tariff_plans` (см. `02-publiknye-dannye-vitrina.md`): лимиты 5/10/20/50/unlimited, флаг расширенных модулей, цены §6.1.

### Gate доступа к модулям

`domains/access_control` (application):

- `ModuleAccessService.can_use_module(user, org, module_code)` — trial / active / expired.
- После истечения: модули closed, **данные и файлы остаются** (read для метаданных? только скачивание своих — уточнить У); повторная подписка восстанавливает доступ.

### Пробный период §6.2

- Набор: обучение с реестром (М05), пульт (М15), **одна** выбранная функция.
- POST выбора функции один раз на trial.
- Покупка тарифа не завершает trial автоматически; POST `/api/v1/subscription/activate-pending`.

### Оплата §6.3

**Infrastructure:** `YooKassaClient` (создание платежа, webhook).

| Use-case | Поведение |
|----------|-----------|
| `CreatePayment` | redirect URL, оферта accepted flag |
| `HandleWebhook` | идемпотентность, активация/продление |
| `UpgradeTariff` | увеличение лимита org; доплата — У |
| `RequestInvoice` | заявка на счёт для юрлица — связь с leads/admin |

Без автопродления. Чек на email — webhook + SMTP.

### API (план)

| Метод | Путь |
|-------|------|
| GET | `/api/v1/subscription/me` |
| POST | `/api/v1/subscription/trial/start` |
| POST | `/api/v1/subscription/trial/select-module` |
| POST | `/api/v1/subscription/checkout` — tariff, period, offer_accepted |
| POST | `/api/v1/billing/yookassa/webhook` |
| POST | `/api/v1/subscription/activate-pending` |
| POST | `/api/v1/subscription/upgrade` |

### События

После оплаты: RabbitMQ `subscription.activated` → инвалидация кэша доступа.

### Тесты

- Trial 14 дней (не 3) — §12.1.
- М18–М21 заблокированы на младших тарифах.
- Webhook повторный не дублирует подписку.

### Реализация (dev, P3 / R-016)

- `checkout` (mock): создаёт `PaymentModel`, выставляет `pending_tariff_code`, статус подписки `pending_activation` (trial не сбрасывается до `activate-pending`).
- `POST /api/v1/billing/mock/complete/{payment_id}` — аналог webhook; при повторе `status=already_completed`, без второго `commit`.
- `POST /api/v1/subscription/activate-pending` — перенос `pending_tariff_code` в `tariff_code`, статус `active`.
- Продакшен: `YooKassaClient` + `HandleWebhook` с той же идемпотентностью по `external_id` — отдельный этап.

### Уточнения §12

Доплата/понижение, сбой платежа, лимит org при trial — не фиксировать в domain до согласования.