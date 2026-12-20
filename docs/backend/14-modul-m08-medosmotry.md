# М08 — Медосмотры

**ТЗ:** §7 М08, §8.1, §17 (связь СФР).

## Домен `domains/medical`

### Сущности

- `MedicalCampaign` — год, вид, медцентр.
- `ExamineeList`, `Referral`, `ExaminationResult`.
- `PsychExamProcess` — отдельный workflow.
- `MedicalCenterContract`, `PriceList`.

### Application

- Подбор по должности, факторам 29н, пол/возраст.
- Excel: календарный план, поимённый список.
- Предупреждения без цен, учёт за счёт работника.
- Передача расходов в М17 по действию пользователя.

### API

Campaigns, employees assignment, referrals, results, exports, transfer-to-sfr.

Краткая выгрузка (не макет приложения Б): `POST /orgs/{org_id}/medical/{campaign_id}/documents/word|excel` → `files`, коды `medical.campaign_word` / `medical.campaign_xlsx`.

### Связи

`employees`, `sout` (факторы), `sfr`, пульт.

### У

Состав сведений, статусы, исправление завершённой кампании — state machine в domain.