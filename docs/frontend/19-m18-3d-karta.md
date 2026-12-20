# М18. 3D-карта предприятия (ТЗ §7, расширенный)

## Цель

Визуализация площадок, зон и рабочих мест со слоями СОУТ, рисков, происшествий, численности, оборудования. **Только старшие тарифы.**

## Требования ТЗ

- Автосборка из СОУТ, работников, рисков, происшествий, оборудования; редактор зон и расстановки мест.
- Слои с цветом по значению; период происшествий 30 дней…всё время.
- Режимы: сверху/изометрия, fullscreen, печать A4.
- Доступ к слоям — по entitlements исходных модулей.

**У:** геометрия, шкалы, агрегация, merge при обновлении данных. BIM/CAD — вне объёма.

## Концептуальные данные

`PlantSite`, `Zone`, `MapLayer`, `LayerStyle`, `WorkplacePlacement`

## Экраны и состояния (`src/`)

| Экран | Состояния |
|-------|-----------|
| `src/modules/m18/pages/PlantMapPage.tsx` | `topDown` \| `isometric`, fullscreen |
| `src/modules/m18/pages/ZoneEditor.tsx` | рисование зон (**У** merge) |
| `src/modules/m18/features/LayerTogglePanel.tsx` | entitlements по слоям |
| `src/modules/m18/pages/WorkplacePlacementList.tsx` | привязка М11 |
| `src/modules/m18/pages/MapPrintLayout.tsx` | A4 |

## Контракт API (ссылки)

- [`../backend/24-modul-m18-3d-karta.md`](../backend/24-modul-m18-3d-karta.md)
- Тариф: [`../backend/05-billing-tarify-podpiska.md`](../backend/05-billing-tarify-podpiska.md)

## Критерии приёмки

Ручная расстановка; печать; оранжевый бейдж на витрине (§11).

## Финальная проверка

- [ ] Gate при тарифе без расширенных ([07](../product/07-tarify-i-oplata.md)).