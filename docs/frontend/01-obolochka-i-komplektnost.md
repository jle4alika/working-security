# Оболочка кабинета и комплектность модулей (ТЗ §7.1, навигация)

## Цель

Единый каркас закрытой части: меню 21 модуля, переключатель организации, тема, мобильная/планшетная работа там, где заявлена (аудит, наряды, экзамен, бот).

## Требования ТЗ §7.1

Для каждого М01–М21: рабочие действия и **все** заявленные виды документов. Заглушки и демо-таблицы без результата не принимаются. Образец документа — приложение Б; формат — как в описании модуля.

## Концептуальные данные

- `ModuleCode` M01…M21, `moduleEntitlement`, `documentKinds[]`
- Глобальный `TrialExpiredGate`, `ExtendedModuleBadge`

## Экраны и состояния (FSD, см. [`00-arhitektura-react-fsd.md`](./00-arhitektura-react-fsd.md))

| Slice / компонент | Состояния |
|-------------------|-----------|
| `widgets/cabinet-shell` (`CabinetShell`) | auth, org selected, `subscriptionExpired` |
| `widgets/module-nav` (`ModuleNav`) | 5 групп, collapsed mobile |
| `features/theme` (`ThemeToggle`) | light/dark (кабинет; публичная — **У**) |
| `features/document-download` (`DownloadJobToast`) | генерация Word/Excel/PDF |

Страницы: тонкие `pages/cabinet/*`; маршруты `/cabinet/:orgId/m01-audit/...` … `/cabinet/:orgId/m21-equipment/...`

## Контракт API (ссылки)

- Права на модуль: `../backend/05-billing-tarify-podpiska.md`
- Асинхронная выдача файлов: `../backend/33-generaciya-dokumentov-i-fayly.md`

## Критерии приёмки

Каждый модуль доступен из меню; при отсутствии права — объяснение и CTA на [07](../product/07-tarify-i-oplata.md).

## Финальная проверка

- [ ] Чек-лист документов по каждому `02-m01-audit.md` … `22-m21-oborudovanie.md` совпадает с ТЗ §7.