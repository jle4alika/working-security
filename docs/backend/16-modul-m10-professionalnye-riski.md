# М10 — Оценка профессиональных рисков

**ТЗ:** §7 М10, §10.1, §8.

## Домен `domains/risk_assessment`

### Сущности

- `Hazard`, `RiskEvent` — база >100/400, ЕТН, СИЗ.
- `PositionRiskCard` — тяжесть×вероятность 1–5, уровни порогов (админ §10.1).
- `ControlMeasure`, `ResidualRisk`.

### Правила

- Риск = произведение; уровни 1–4 / 5–9 / 10–15 / 16–25.
- **Не** менять формулу на свою (ТЗ).

### Application

- Комиссия, методика, отчёты Word/Excel.
- Меры в М16, опасности в М03/М12, наряды М14.

### API

Cards CRUD, admin thresholds, `POST …/risk_assessment/{id}/documents/word|excel` (краткая выгрузка в `files`, не полный отчёт комиссии).

### Admin

PATCH `/api/v1/admin/risk-levels` — границы шкалы.