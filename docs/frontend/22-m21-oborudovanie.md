# М21. Оборудование и испытания (ТЗ §7, расширенный)

## Цель

Реестр техники и СИЗ для испытаний; график; 10 журналов Word; QR-бирки.

## Требования ТЗ

- Справочник вида: операция, периодичность, основание; массовое добавление однотипных единиц.
- Паспорт, фото, протокол; next date от периодичности; просрочка; массовая проверка по одному протоколу.
- 10 журналов Word (электроинструмент, СИЗ, такелаж…).
- Годовой график Word/Excel; реестр; печать QR-бирок.

**У:** идентификаторы, страница QR, права при сканировании.

## Концептуальные данные

`EquipmentUnit`, `InspectionDue`, `ProtocolBatch`, `QrLabel`

## Экраны и состояния (`src/`)

| Экран | Состояния |
|-------|-----------|
| `src/modules/m21/pages/EquipmentRegistryPage.tsx` | реестр, просрочка |
| `src/modules/m21/pages/UnitCardPage.tsx` | паспорт, фото |
| `src/modules/m21/pages/MassInspectionWizard.tsx` | один протокол на партию |
| `src/modules/m21/pages/JournalBatchExport.tsx` | 10 журналов |
| `src/modules/m21/pages/QrPrintSheet.tsx` | бирки A4 |
| `src/pages/public/equipment/QrLookup.tsx` | **У** scope публичного чтения |

## Контракт API (ссылки)

- [`../backend/27-modul-m21-oborudovanie.md`](../backend/27-modul-m21-oborudovanie.md)
- Документы: [`../backend/33-generaciya-dokumentov-i-fayly.md`](../backend/33-generaciya-dokumentov-i-fayly.md)

## Критерии приёмки

Массовые испытания (§11); слой оборудования на М18.

## Финальная проверка

- [ ] Все 10 журналов из ТЗ.