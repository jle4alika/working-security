# М15. Пульт специалиста (ТЗ §7)

## Цель

Сводный индекс 0–100 по направлениям; дела и лента; отчёт руководителю; доступен в пробном периоде.

## Требования ТЗ

- Направления: обучение, медосмотры, инструктажи, СИЗ, СОУТ, риски, инструкции, происшествия, наряды, мероприятия — доля своевременных.
- Общий индекс; исключение направлений без данных/вне тарифа с перераспределением весов (**У** веса).
- Шкала: ≥80 хорошо; 60–79 замечания; <60 внимание.
- Дела: просрочка, затем 7 дней; deep links в модули.
- Лента 90 дней; по org — «лепестки», проблемы, прогноз расходов.
- Word сводка руководителю + публичная ссылка (`POST /cockpit/orgs/{org_id}/share`, страница `/p/cockpit/:token`).

## Концептуальные данные

`CockpitIndex`, `DirectionScore`, `TaskQueueItem`, `WeeklyFeedEvent`

## Экраны и состояния (`src/`)

| Экран | Состояния |
|-------|-----------|
| `src/modules/m15/pages/CockpitOverviewPage.tsx` | индекс, шкала |
| `src/modules/m15/pages/OrganizationRadarView.tsx` | «лепестки» по org |
| `src/modules/m15/pages/TaskQueuePage.tsx` | дела, deep link |
| `src/modules/m15/pages/ExpenseForecastChart.tsx` | прогноз |
| `src/modules/m15/features/ManagerSummaryExport.tsx` | Word + публичная ссылка |

## Контракт API (ссылки)

- [`../backend/21-modul-m15-pult.md`](../backend/21-modul-m15-pult.md)
- Публичная ссылка: [`../backend/30-bezopasnost-i-personalnye-dannye.md`](../backend/30-bezopasnost-i-personalnye-dannye.md)

## Критерии приёмки

Пробный доступ; переход к исправлению; отчёт Word (§11).

## Финальная проверка

- [ ] Веса не подменять произвольно ([13](../product/13-utochneniya-interfejs.md)).