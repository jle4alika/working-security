# М07. Табель Т-13 (ТЗ §7)

## Цель

Графики 5-дневка/смены; месячный Т-13 Excel; импорт из 1С:ЗУП; предупреждения неявки для обучения, медосмотров и инструктажей.

## Требования ТЗ

- Производственный календарь; история графиков; прошлые месяцы по историческому графику.
- Коды явки, ночные, отпуск, больничный и др.; месячный Т-13 Excel.
- Импорт 1С:ЗУП с предпросмотром (без постоянной синхронизации).
- Предупреждения при обучении/инструктаже/медосмотре/стажировке; перерыв >60 дней → внеплановый инструктаж.

**У:** форматы 1С, коды времени, конфликты импорта.

## Концептуальные данные

`WorkSchedule`, `TimesheetMonth`, `AttendanceCode`, `Import1CPreview`

Связи: → М05, М06, М08 (даты явки)

## Экраны и состояния (`src/`)

| Экран | Состояния |
|-------|-----------|
| `src/modules/m07/pages/TimesheetCalendarPage.tsx` | `editing`, `readonly` (закрытый месяц) |
| `src/modules/m07/pages/ScheduleHistoryPage.tsx` | список версий графика |
| `src/modules/m07/pages/Import1CWizard.tsx` | `preview`, `conflict` (**У**), `applied` |
| `src/modules/m07/features/AbsenceAlertsPanel.tsx` | предупреждения по событиям М05/М06/М08 |

## Контракт API (ссылки)

- [`../backend/13-modul-m07-tabel.md`](../backend/13-modul-m07-tabel.md)
- Импорт 1С: [`../backend/29-integracii-vneshnie.md`](../backend/29-integracii-vneshnie.md)
- Связи §8: [`../backend/28-obshchie-svyazi-dannyh.md`](../backend/28-obshchie-svyazi-dannyh.md)

## Критерии приёмки

Т-13 Excel; смена графика с пересчётом; предупреждение в день обучения при неявке (§11).

## Финальная проверка

- [ ] Исходящие даты согласованы с М05/М08/М06 ([09](../product/09-svyazi-dannyh-produkt.md)).