# М10. Оценка профессиональных рисков (ТЗ §7)

## Цель

Матрица тяжесть×вероятность; мероприятия; карты должности; связь с инструкциями, СИЗ, планом.

## Требования ТЗ

- База опасностей/событий; ЕТН и СИЗ; уровни 1–4 низкий … 16–25 экстремальный (границы — админ).
- Меры и сроки; остаточный риск.
- Word карта должности, Excel реестр, отчёт.
- Высокие риски → годовой план М16.

**У:** шкалы, полная база, остаточная оценка.

## Концептуальные данные

`RiskAssessment`, `Hazard`, `RiskScore`, `ResidualRisk`, `Measure`

## Экраны и состояния (`src/`)

| Экран | Состояния |
|-------|-----------|
| `src/modules/m10/pages/RiskAssessmentList.tsx` | фильтры должностей |
| `src/modules/m10/pages/PositionRiskMapEditor.tsx` | расчёт баллов, меры |
| `src/modules/m10/pages/RiskMatrixView.tsx` | heatmap |
| `src/modules/m10/pages/MeasuresPlanner.tsx` | сроки, остаточный риск |

## Контракт API (ссылки)

- [`../backend/16-modul-m10-professionalnye-riski.md`](../backend/16-modul-m10-professionalnye-riski.md)
- Справочники рисков: [`../backend/32-spravochniki-formy-import-prilozheniya.md`](../backend/32-spravochniki-formy-import-prilozheniya.md)

## Критерии приёмки

Произведение баллов как в ТЗ; админские границы уровней.

## Финальная проверка

- [ ] Экспорт в М03, М12, М16, М18.