# М14. Наряды-допуски (ТЗ §7)

## Цель

Наряды на высоту, ОЗР, электроустановки и др.; проверка допуска бригады до выдачи; журналы.

## Требования ТЗ

- Справочник оснований №782н и др.; опасности из профрисков.
- Проверка ролей: обучение, медосмотр, группы, СИЗ, самостоятельный допуск — **блокировки до выдачи**.
- Жизненный цикл: черновик → выдача → ежедневный допуск → продление → закрытие/аннулирование.
- Word наряд; журнал периода.

**У:** блокирующие нарушения, переходы по видам работ.

## Концептуальные данные

`WorkPermit`, `PermitType`, `DailyAdmission`, `CrewComplianceCheck`

## Экраны и состояния (`src/`)

| Экран | Состояния |
|-------|-----------|
| `src/modules/m14/pages/PermitListPage.tsx` | фильтры по виду работ |
| `src/modules/m14/pages/PermitEditor.tsx` | `draft` → `issued` |
| `src/modules/m14/features/CrewValidationPanel.tsx` | `blocking` \| `warnings` |
| `src/modules/m14/pages/DailyAdmissionPage.tsx` | mobile, ежедневный допуск |
| `src/modules/m14/features/PermitCopyFromSimilar.tsx` | копия наряда |

## Контракт API (ссылки)

- [`../backend/20-modul-m14-naryady-dopusk.md`](../backend/20-modul-m14-naryady-dopusk.md)

## Критерии приёмки

Проблемы до выдачи; наряд Word; данные из М05/М08/М12 (§11).

## Финальная проверка

- [ ] Обратный отсчёт срока.