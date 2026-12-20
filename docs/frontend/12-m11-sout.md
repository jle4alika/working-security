# М11. СОУТ (ТЗ §7)

## Цель

Импорт .sout, 817н, Excel, Word, ФГИС; рабочие места; 1-Т; декларация; XML ФГИС.

## Требования ТЗ

- Мастер импорта с запоминанием маппинга; .xls → .xlsx на клиенте предупреждение.
- 14 групп факторов; класс; гарантии; привязка работника; улучшения.
- 1-Т на 31.12; сверка показателей; перенумерация → Excel+XML.
- Выходные: сводная, вредные места, 1-Т, перенумерация, мероприятия Word.

**У:** схемы файлов, версии 1-Т, аналогичные места.

## Концептуальные данные

`SoutImport`, `Workplace`, `FactorGroup`, `Declaration`, `FgisExport`

## Экраны и состояния (`src/`)

| Экран | Состояния |
|-------|-----------|
| `src/modules/m11/pages/SoutImportWizard.tsx` | `mapping`, `validating`, `committed` |
| `src/modules/m11/pages/WorkplaceListPage.tsx` | список мест |
| `src/modules/m11/pages/Form1TBuilder.tsx` | сверка 31.12 |
| `src/modules/m11/pages/RenumberingTool.tsx` | Excel+XML |
| `src/modules/m11/pages/FgisXmlDownload.tsx` | выгрузка |

## Контракт API (ссылки)

- [`../backend/17-modul-m11-sout.md`](../backend/17-modul-m11-sout.md)
- ФГИС: [`../backend/29-integracii-vneshnie.md`](../backend/29-integracii-vneshnie.md)

## Критерии приёмки

Массовый импорт СОУТ (§11); XML по схеме.

## Финальная проверка

- [ ] Факторы в М08, слой карты М18.