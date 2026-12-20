# М08. Медосмотры (ТЗ §7)

## Цель

Кампании осмотров; подбор по №29н; направления; психиатрическое освидетельствование; передача расходов в СФР по действию пользователя.

## Требования ТЗ

- Кампания: год, вид, медцентр; подбор работников по должности, факторам, полу, возрасту.
- Excel планы/списки; направления на печать; цены и договоры; предупреждения.
- Результаты в карточке работника; расходы в М17 по явному действию.

**У:** состав сведений, статусы, классификаторы, исправление завершённой кампании.

## Концептуальные данные

`MedicalCampaign`, `Referral`, `ExamResult`, `PsychExamProcess`

Связи: факторы из М11 → М17

## Экраны и состояния (`src/`)

| Экран | Состояния |
|-------|-----------|
| `src/modules/m08/pages/CampaignListPage.tsx` | `draft`, `active`, `closed` |
| `src/modules/m08/pages/CampaignBuilder.tsx` | подбор, предпросмотр списка |
| `src/modules/m08/pages/EligibleEmployeesTable.tsx` | фильтры №29н |
| `src/modules/m08/pages/ReferralPrintBatch.tsx` | пакет направлений |
| `src/modules/m08/features/SendCostsToSfrAction.tsx` | подтверждение → М17 |

## Контракт API (ссылки)

- [`../backend/14-modul-m08-medosmotry.md`](../backend/14-modul-m08-medosmotry.md)
- Связи §8: [`../backend/28-obshchie-svyazi-dannyh.md`](../backend/28-obshchie-svyazi-dannyh.md)

## Критерии приёмки

Списки Excel; направления; связь с факторами СОУТ (§11).

## Финальная проверка

- [ ] Факторы из [12-m11-sout](12-m11-sout.md).