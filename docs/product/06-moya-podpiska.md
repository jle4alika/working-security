# «Моя подписка» (ТЗ §5.3)

## Цель

Показать активный и ожидающий тариф, ручное включение купленного плана во время пробного периода, контакты персонального менеджера при спецобслуживании.

## Требования ТЗ

- Отображение приобретённого тарифа.
- Покупка **не** завершает пробный период автоматически; купленный тариф ждёт **ручного включения** здесь.
- Контакты персонального менеджера при специальном тарифе.

**У:** история платежей, поля экрана, порядок включения нескольких предоплаченных тарифов — по кабинету референса.

## Концептуальные данные

- `SubscriptionState`: `trial` \| `active` \| `expired` \| `pendingActivation`
- `PurchasedPlan`: tariffId, period, paidAt, status `waiting` \| `active`
- `SpecialCare`: managerName, phones, messengers (MAКС и др. — контакты, не интеграция)

## Экраны и состояния (`src/`)

| Экран | Состояния |
|-------|-----------|
| `src/pages/cabinet/subscription/MySubscriptionPage.tsx` | `loading`, `trialActive`, `pendingPlan`, `active`, `expired` |
| `src/pages/cabinet/subscription/ActivatePlanCard.tsx` | подтверждение включения ожидающего тарифа |
| `src/pages/cabinet/subscription/ManagerContactsCard.tsx` | видим при special tier |

## Контракт API (ссылки)

- `GET /api/v1/subscription/me`, активация ожидающего тарифа — [`../backend/05-billing-tarify-podpiska.md`](../backend/05-billing-tarify-podpiska.md)

## Критерии приёмки (ТЗ §11)

- Пробный период продолжается после оплаты до ручного включения тарифа.
- После включения — полный доступ по матрице [07](07-tarify-i-oplata.md).

## Финальная проверка

- [ ] Состояние `expired`: разделы закрыты, данные сохранены ([07](07-tarify-i-oplata.md)).
- [ ] Ссылка на оплату/смену тарифа согласована с [07](07-tarify-i-oplata.md).