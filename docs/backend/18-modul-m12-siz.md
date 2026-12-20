# М12 — Средства индивидуальной защиты

**ТЗ:** §7 М12, §8.

## Домен `domains/ppe`

### Сущности

- `EtnProfession`, `PpeNorm` — база 767н (версия).
- `PositionPpeKit`, `PpeIssue`, `PpeWriteOff`.
- `PpeBudgetLine`.

### Application

- Неточный поиск профессии.
- Комплекты должности, цены, бюджет на численность.
- Добавление из рисков М10.
- Выдача: срок носки, просрочка замены.
- Документы: личная карточка, нормы Excel, акты.

### API

Search ETN, kits, issues, inventory acts, exports.

Краткая выгрузка выдачи (не личная карточка): `POST /orgs/{org_id}/ppe/{issue_id}/documents/word|excel` → `files`, коды `ppe.issue_word` / `ppe.issue_xlsx`. SQL роутера вынесен в `application/ppe` и `ppe_store`.

### Связи

`employees`, `risk_assessment`, М04, наряды М14.