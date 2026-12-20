# Заявки на подключение и специальный тариф

**ТЗ:** §6.4, §11 (заявка с тарифом и без).

## Домен `domains/leads`

### Сущность `ConnectionRequest`

Поля формы §6.4: обращение, организация, email, phone, contact_method, convenient_time, tariff (опционально из карточки), org_count, comment, captcha, policy_ack.

Статусы: `new`, `in_progress`, `approved`, `rejected`.

### Сущность `SpecialTariffApplication`

Основание (клуб/договор), номер договора/билета, проверка админом, результат — персональные цены на user (флаги в `billing`).

## API (план)

| Метод | Путь | Auth |
|-------|------|------|
| POST | `/api/v1/public/leads/connection` | нет |
| POST | `/api/v1/public/leads/special-tariff` | нет |
| GET/PATCH | `/api/v1/admin/leads/...` | оператор |

Успешный экран, обязательность полей, получатель письма — **У**; заложить `validation_schema_version`.

## Application

- `SubmitConnectionRequest` — captcha, сохранение, уведомление оператора через SMTP (`SMTP_OPERATOR_EMAIL` / `SMTP_FROM_EMAIL`). При `SMTP_ENABLED=false` — только лог. То же для `POST /public/leads/special-tariff`.
- `ApproveSpecialTariff` (admin) — привязка pricing overrides к user.

## Админ §10.1

Обработка заявок и ручное подключение подписки — use-cases в `domains/admin` вызывают `billing` и `leads`.

## Тесты

- Отправка с предзаполненным tariff из query/body.
- Captcha как в регистрации.

## Связи

- Не CRM МАКС/Telegram — только поле «способ связи».
- Индивидуальное обращение из подвала — можно общий endpoint с type=individual.