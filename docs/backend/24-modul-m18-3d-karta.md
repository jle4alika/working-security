# М18 — 3D-карта предприятия (расширенный)

**ТЗ:** §7 М18, §6.1, §8.1.

## Домен `domains/plant3d`

### Сущности

- `Site`, `Building`, `Zone`, `WorkplacePlacement` на карте.
- `MapLayer` — классы СОУТ, риски, происшествия, численность, оборудование.
- `LayoutRevision` — ручная расстановка vs автосборка.

### Application

- Автосборка из М11, M05, М10, М13, М21.
- Редактор геометрии зон (координаты 2D/изометрия — без BIM).
- Агрегация цвета по значению слоя.
- Доступ к слоям по тарифу исходных разделов.

### API

Layout CRUD, layers data, cards, print A4.

### Feature flag

`ModuleAccessService` + tariff extended.

### У

Автогеометрия, сохранение при обновлении данных — merge policy в application.