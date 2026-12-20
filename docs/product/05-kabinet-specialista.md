# Кабинет специалиста и организации (ТЗ §5.2)

## Цель

Единая точка работы специалиста с несколькими организациями в лимите тарифа; выбор активной организации определяет все модули; пульт агрегирует показатели по всем организациям.

## Требования ТЗ

**Онбординг:** регистрация → тариф или пробный доступ → добавление организации → работа с данными.

**Модель:** записи привязаны к учётной записи **и** организации; переключатель организации меняет рабочий набор; пульт — сквозной.

**У (не выдумывать):** реквизиты организации, обязательность полей, архив/удаление, импорт организаций, поведение при исчерпании лимита. Произвольные командные роли **не** в объёме.

## Концептуальные данные

- `Organization`: id, accountId, реквизиты (уточняются), статус.
- `WorkspaceContext`: `currentOrganizationId`, список доступных org, entitlements с [07-tarify-i-oplata.md](07-tarify-i-oplata.md).
- Связанные сущности — [09-svyazi-dannyh-produkt.md](09-svyazi-dannyh-produkt.md).

## Экраны и состояния (`src/`)

| Экран | Состояния |
|-------|-----------|
| `src/pages/cabinet/onboarding/OnboardingFlow.tsx` | `selectPlan`, `trial`, `createOrg`, `ready` |
| `src/pages/cabinet/layout/CabinetLayout.tsx` | меню 21 модуля, org switcher, тема |
| `src/features/organization/OrgSwitcher.tsx` | список, `atLimit`, disabled модулей по тарифу |
| `src/features/organization/OrganizationForm.tsx` | create/edit — поля по приложению Д (**У**) |
| `src/pages/cabinet/DashboardRedirect.tsx` | после входа → пульт или последний модуль |

Навигация модулей: группы как на витрине; М18–М21 — с бейджем «расширенный», блок при отсутствии entitlement.

## Контракт API (ссылки)

- Организации и контекст — [`../backend/04-organizacii-i-kabinet.md`](../backend/04-organizacii-i-kabinet.md)
- Лимиты org и модули — [`../backend/05-billing-tarify-podpiska.md`](../backend/05-billing-tarify-podpiska.md)

## Критерии приёмки

- Смена организации не смешивает данные на экранах (ТЗ §11).
- Нельзя превысить лимит организаций без апгрейда (**У** — точный UX при попытке).
- Все модули видны в меню; недоступные по тарифу/пробному — с объяснением.

## Финальная проверка

- [ ] Контекст org в каждом запросе к API согласован с [`../backend/30-bezopasnost-i-personalnye-dannye.md`](../backend/30-bezopasnost-i-personalnye-dannye.md).
- [ ] Онбординг согласован с пробным периодом [07](07-tarify-i-oplata.md).