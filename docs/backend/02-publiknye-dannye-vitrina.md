# Публичная витрина (API для каталога и тарифов)

**ТЗ:** §4, §6.1 (витрина), §11 (приёмка публичной части).

## Назначение

Клиент рисует landing; backend отдаёт **согласованные данные**: тарифы, группы модулей, FAQ, показатели (21 раздел, 14 дней trial, форматы документов), доступность модулей по тарифу, специальный блок.

Статус **П** — цены и состав из §6.1 обязательны.

## Домен

`domains/marketing` или `domains/public_catalog`:

- **domain:** `TariffPlan`, `ModuleCatalogItem`, `FaqItem` (value objects с id и edition).
- **application:** `GetBillingPageQuery`, `GetModuleLandingQuery(module_code)`.
- **infrastructure:** чтение из таблиц, заполняемых админом/сидером (не хардкод в коде после MVP).
- **presentation:** `presentation/v1/public/` — без авторизации, rate limit.

## Модель данных (черновик)

| Таблица | Поля |
|---------|------|
| `tariff_plans` | code, name, org_limit, monthly_price, yearly_price, includes_extended_modules, is_recommended, sort_order |
| `module_definitions` | code M01–M21, group_key, title, slug, is_extended, public_description_ref |
| `tariff_module_access` | tariff_id, module_id, enabled |
| `faq_entries` | question, answer_html, sort_order, scope=landing |
| `landing_metrics` | key, value, label (для блока показателей) |

Редакция контента: `content_version` для инвалидации кэша Redis.

## API (план)

| Метод | Путь | Ответ |
|-------|------|--------|
| GET | `/api/v1/public/billing` | тарифы, период month/year, месячный эквивалент года, модули по группам |
| GET | `/api/v1/public/modules` | список 21 карточки |
| GET | `/api/v1/public/modules/{code}` | тексты для страницы модуля (после согласования копирайта) |
| GET | `/api/v1/public/faq` | FAQ landing |

Query `period=month|year` для переключателя §4.1.

## Бизнес-правила

- Годовые цены: 50k/70k/… и эквиваленты 4167/… — из §6.1.
- Расширенные М18–М21 только для тарифов с флагом `includes_extended_modules`.
- Специальный тариф на витрине — отдельный блок без публичных цен (§6.4).

## Интеграции

- Яндекс.Метрика — только фронт; backend не обязателен, кроме опционального consent cookie API (см. `30-bezopasnost-i-personalnye-dannye.md`).

## Тесты

- Snapshot JSON витрины против эталонных значений §6.1.
- 21 модуль в каталоге, 5 групп §4.1.

## Этапы

1. Сидер из ТЗ v2.0.
2. Ручки read-only + кэш.
3. Админ-редактор (фаза 2, §10.1 частично).