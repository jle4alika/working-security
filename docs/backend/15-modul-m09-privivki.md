# М09 — Прививки

**ТЗ:** §7 М09, §11.

## Домен `domains/vaccination`

### Сущности

- `VaccinationSchedule`, `VaccinationEvent`, `Refusal`, `MedicalExemption`.
- Справочники: 1122н, 825, календари.

### Application

- Предложения по должности/подразделению/возрасту/деятельности.
- Курсы, бустеры, ежегодный грипп.
- Массовая запись после визита.
- Документы: список в центр, уведомления, журнал, годовой план.

### API

Calendar 12 мес, employee vaccination card, bulk update, `POST …/vaccination/{id}/documents/word|excel` (краткая выгрузка в `files`, не макет приложения Б). SQL роутера вынесен в `application/vaccination` и `vaccination_store`.

### Связи

Пульт сроки; эндемии — документ по ссылке.

### У

Схемы доз, сроки хранения — edition_id.