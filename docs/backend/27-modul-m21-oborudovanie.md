# М21 — Оборудование и испытания (расширенный)

**ТЗ:** §7 М21, §8.1, §11 (QR).

## Домен `domains/equipment`

### Сущности

- `EquipmentUnit`, `EquipmentTypeCatalog`, `InspectionOperation`.
- `InspectionRecord`, `MassInspectionBatch`.
- `QrLabel`.

### Application

- Реестр, периодичность от последней проверки, просрочка.
- Массовая проверка по одному протоколу.
- 10 журналов Word + график, реестр Excel, QR бирки.

### API

Units CRUD, inspections, mass protocol, qr resolve (public read?), exports.

### Связи

М18 слой оборудования.

### У

Права при сканировании QR, размер бирки — policy configuration.