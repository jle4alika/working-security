# М06 — Программы и стажировки

**ТЗ:** §7 М06, §11.

## Домен `domains/curricula`

### Сущности

- `TrainingProgram` — тип (А/Б/В, первая помощь, СИЗ…), статусы draft/approved/archived.
- `ProgramContentBlock` — факторы СОУТ, риски, оборудование.
- `InternshipOrder`, `PracticeDiary`, `TerritoryQuest`.

### Правила domain

- Б: ≥16 ч, 25% практики; первая помощь: 8 ч, 50% практики.
- Стажировка: проверка инструктажей на дату, ≥2 смены (табель М07).

### Документы

Приказ о стажировке, лист, приказ о допуске; квест с планшета.

### API

Programs CRUD, approve, internships, quest attempts.

Краткая выгрузка (не макет приложения Б): `POST /orgs/{org_id}/curricula/{program_id}/documents/word|excel` и `POST /orgs/{org_id}/curricula/internships/{order_id}/documents/word|excel` → `files`, коды `curricula.program_*` / `curricula.internship_*`.

### Связи

`employees`, `sout` factors, `timesheet` shifts.