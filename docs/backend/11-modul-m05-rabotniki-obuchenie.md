# М05 — Работники и обучение

**ТЗ:** §7 М05, §8, §11 (массовый импорт).

## Домен `domains/employees` (ядро) + `domains/training`

### Сущности employees

- `Employee`, `Department`, `Position`, `PositionProfile` (программы 29н/342н).

### Сущности training

- `Briefing` (вводный, первичный, …), журналы со сквозной нумерацией.
- `TrainingProtocol`, `InternshipAdmission`.
- `TrainingSchedule`, `BudgetForecast`, `TrainingCenterRequest`.

### Application

- Импорт Excel/ручной ввод, экспорт реестра.
- Протокол Word + файл реестра Минтруда, обратная загрузка рег. номеров.
- Сроки: ближайшие/просроченные → пульт, табель М07.

### API

`/api/v1/orgs/{org_id}/employees/…`, `/training/…`, import endpoints.

### Интеграции

Импорт форматов Минтруда — `29-importy-spravochniki-prilozheniya.md`.

### У

Дубли, полная карточка, профили — dedup service по ФИО+ДР (если появится).