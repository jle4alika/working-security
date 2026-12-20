# М13. Происшествия и микротравмы (ТЗ §7)

## Цель

Пошаговая регистрация НС/микротравмы; комиссия; акты; аналитика; связь с планом и пультом.

## Требования ТЗ

- Этапы с датами, обратным отсчётом, срочными действиями.
- Комиссия, документы, фото; акт Н-1; журнал; микротравмы — отдельный журнал.
- Внеплановый инструктаж; аналитика тяжести и «дней без НС».

**У:** ветвление тяжести/групповой случай, поля, формы.

## Концептуальные данные

`Incident`, `InvestigationStage`, `Microtrauma`, `N1Act`

## Экраны и состояния (`src/`)

| Экран | Состояния |
|-------|-----------|
| `src/modules/m13/pages/IncidentWizard.tsx` | stepper по этапам |
| `src/modules/m13/pages/InvestigationBoard.tsx` | сроки, обратный отсчёт |
| `src/modules/m13/pages/AnalyticsDashboard.tsx` | тяжесть, дни без НС |
| `src/modules/m13/pages/MicrotraumaJournalPage.tsx` | отдельный журнал |

## Контракт API (ссылки)

- [`../backend/19-modul-m13-proisshestviya.md`](../backend/19-modul-m13-proisshestviya.md)
- Документы: [`../backend/33-generaciya-dokumentov-i-fayly.md`](../backend/33-generaciya-dokumentov-i-fayly.md)

## Критерии приёмки

Акт Н-1 Word; мероприятия в М16; слой на М18.

## Финальная проверка

- [ ] Сроки в пульте М15.