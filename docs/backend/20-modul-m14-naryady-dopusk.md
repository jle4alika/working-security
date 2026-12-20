# М14 — Наряды-допуски

**ТЗ:** §7 М14, §8.1.

## Домен `domains/work_permits`

### Сущности

- `PermitTemplate` — высота, огонь, ОЗП, электро, общая; справочник 782н/884н/…
- `WorkPermit` — state machine: draft→issued→daily→extended→closed/void.
- `PermitParticipant` — проверка обучения, медосмотра, групп, СИЗ.

### Application

- Pre-issue validation — блокеры до выдачи.
- Обратный отсчёт, копия похожего наряда.
- Word наряд, журнал периода.

### API

Templates, permits, daily extensions, validation preview, exports.

### Связи

Читает: `training`, `medical`, `ppe`, `risk_assessment`, `employees`.