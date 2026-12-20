# М01. Аудит по чек-листу (ТЗ §7)

## Цель

Чек-листы охраны труда и ПБ; фото; офлайн на мобильных; отчёт Word; ссылка руководителю без регистрации.

## Требования ТЗ

- Блоки: обязательные + отраслевые (транспорт, строительство, офис, производство…); >1000 пунктов (база приложения А).
- Основание, нарушение, штрафы для должностного лица, ИП, ЮЛ.
- Автосохранение; телефон/планшет; офлайн + синхронизация; фото со сжатием.
- Несколько проверок, динамика, контроль устранения и просрочки; публичная ссылка руководителю.
- Word: титул, оглавление, диаграммы блоков, нарушения с фото, суммы штрафов, план устранения.
- Админ правит пункты/основания/штрафы ([11-admin-operator](../product/11-admin-operator.md)).

**У:** справочник, варианты ответов, суммирование штрафов, конфликт синхронизации, права/срок ссылки, образец отчёта.

## Концептуальные данные

`Audit`, `AuditBlock`, `AuditItem`, `Violation`, `Photo`, `RemediationPlan`, `ManagerShareToken`

Связи: → мероприятия [18-m16-plan-meropriyatiy](18-m16-plan-meropriyatiy.md), пульт [17-m15-pult](17-m15-pult.md)

## Экраны и состояния (`src/`)

| Экран | Состояния |
|-------|-----------|
| `src/modules/m01/pages/AuditListPage.tsx` | list, filters |
| `src/modules/m01/pages/AuditRunPage.tsx` | `online`, `offlineQueue`, `syncConflict` (**У**) |
| `src/modules/m01/pages/AuditItemForm.tsx` | ответ, фото, штраф preview |
| `src/modules/m01/pages/AuditDynamicsPage.tsx` | тренды, просрочка |
| `src/modules/m01/features/ManagerShareDialog.tsx` | copy link, revoke (**У**) |
| `src/pages/public/share/ManagerAuditView.tsx` | token scope |

## Контракт API (ссылки)

- `../backend/07-modul-m01-audit.md`
- `../backend/07-modul-m01-audit.md`
- Синхронизация офлайн: контракт `POST …/audits/sync` в `../backend/07-modul-m01-audit.md`. Очередь IndexedDB: `features/audit-offline-sync`, экраны списка и карточки M01.

## Критерии приёмки

Полный проход чек-листа; Word; ссылка без логина; офлайн→online (§11).

## Финальная проверка

- [ ] Все заявленные разделы Word.
- [ ] Изоляция токена ([10](../product/10-bezopasnost-i-legal.md)).