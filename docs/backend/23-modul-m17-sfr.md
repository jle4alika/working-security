# М17 — Возмещение из СФР

**ТЗ:** §7 М17, §8.2 (не автоотправка в гос. систему), §10.1.

## Домен `domains/sfr`

### Сущности

- `SfrYearCase` — режим расчёта 20%/30%/трёхлетний.
- `SfrActivity` — справочник 347н/497н (админ).
- `SfrExpenseTransfer` — перенос сумм из обучения/медосмотров/СИЗ.
- `SfrDocumentBundle` — заявление, план, отчёт.

### Application

- Расчёты по описанию ТЗ (точные формулы — приложение В, У).
- Предупреждение превышения лимита.
- Отсчёт до 1 августа, история по годам.
- **Генерация файлов only** — без API отправки в СФР.

### API

Cases, activities, transfers, validation, exports Word/Excel. Admin-справочник: `GET/POST /admin/sfr/activities`, `PATCH/DELETE /admin/sfr/activities/{id}` (удаление пишет `admin.sfr_activity.delete`).

### Связи

`medical`, `training`, `ppe` — суммы по user action.