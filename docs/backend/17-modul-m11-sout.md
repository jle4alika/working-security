# М11 — СОУТ

**ТЗ:** §7 М11, §8.2 (XML ФГИС), §11 (массовый импорт).

## Домен `domains/sout`

### Сущности

- `Workplace`, `FactorGroup` (14 групп), `AssessmentClass`.
- `SoutImportJob` — .sout, 817н, Excel, Word, ФГИС; mapping columns.
- `Form1T`, `RenumberingProtocol`.

### Application

- Импорт с запоминанием column mapping.
- Привязка работника к месту → медосмотры.
- Уникальность номеров мест, XML/Excel для ФГИС.
- Взаимные проверки с 1-Т и работниками на 31.12.

### API

Workplaces, import, factors, declarations, exports (сводная, 1-Т, перенумерация).

Краткая сводка рабочего места (XML ФГИС остаётся отдельной ручкой): `POST /orgs/{org_id}/sout/{workplace_id}/documents/word|excel` → `files`, коды `sout.workplace_word` / `sout.workplace_xlsx`.

### Infrastructure

Парсеры файлов — plugins по типу; .xls→xlsx предупреждение.

### У

Схемы файлов, аналогичные места, сроки 5 лет — приложения А/Г/В.