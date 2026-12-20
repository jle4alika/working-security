# Обзор ТЗ и карта документации (продукт / клиент)

## Цель

Зафиксировать границу между серверной реализацией и документацией клиента, SaaS-продукта и приёмки по ТЗ «Платформа для специалиста по охране труда» (версия 2.0, 07.11.2026). Исходный текст — файл ТЗ `TZ_Ohrana_truda_55_SaaS (1).docx` (версия 2.0, 07.11.2026), путь: `/home/jle4alika/.var/app/org.telegram.desktop/data/TelegramDesktop/tdata/temp_data/TZ_Ohrana_truda_55_SaaS (1).docx`.

## Требования ТЗ (рамка)

- Функциональный аналог УРСОТ; референс: https://ursot11.com/billing/
- 21 рабочий модуль (17 основных + 4 расширенных по старшему тарифу); расширенные — **в объёме**, не «второй этап».
- Статусы: **П** (проверено публично), **О** (заявлено, кабинет не верифицирован), **У** (уточнить у заказчика).
- Закрытые экраны и точные макеты — по **приложению Д** ТЗ; до утверждения — по публичным описаниям модулей (раздел 13).

## Концептуальные роли и контуры

| Роль | Контур | Документ |
|------|--------|----------|
| Гость | Публичная витрина, описания модулей, юридические страницы | `02`, `03`, `10` |
| Специалист (владелец кабинета) | Регистрация, организации, модули М01–М21, подписка | `04`–`08`, `frontend/*` |
| Руководитель (без регистрации) | Публичная ссылка на сводку/аудит | [`frontend/02-m01-audit`](../frontend/02-m01-audit.md), [`frontend/16-m15-pult`](../frontend/16-m15-pult.md) |
| Работник (без регистрации) | QR экзамена, учебный чат-бот | [`frontend/20-m19-ekzamenator`](../frontend/20-m19-ekzamenator.md), [`frontend/21-m20-uchebnyj-chatbot`](../frontend/21-m20-uchebnyj-chatbot.md) |
| Администратор оператора | Заявки, спецтариф, справочники | `11` |
| Эксперт (МАКС, человек) | Контакты в «Моей подписке», не автоматизация | `06`, `07` |

Инфраструктура и стек в ТЗ не заданы (п. 10.3); размещение данных в РФ — требование продукта, детали — в [10-bezopasnost-i-legal.md](10-bezopasnost-i-legal.md) со ссылкой на backend.

## Карта пунктов ТЗ → файлы

| Пункт ТЗ | Содержание | Документ |
|----------|------------|----------|
| §4.1–4.2 | Витрина тарифов, навигация, визуал | [02-public-vitrina-tarifov.md](02-public-vitrina-tarifov.md) |
| §4.3 | Публичные страницы модулей | [03-stranicy-moduley-public.md](03-stranicy-moduley-public.md) |
| §5.1 | Регистрация, вход, восстановление | [04-uchotnaya-zapis.md](04-uchotnaya-zapis.md) |
| §5.2 | Кабинет, организации, контекст данных | [05-kabinet-specialista.md](05-kabinet-specialista.md) |
| §5.3 | «Моя подписка» | [06-moya-podpiska.md](06-moya-podpiska.md) |
| §6.1–6.3 | Тарифы, пробный период, ЮKassa | [07-tarify-i-oplata.md](07-tarify-i-oplata.md) |
| §6.4 | Заявки, спецтариф, индивидуальное обращение | [08-zayavki-i-specialnyy-tarif.md](08-zayavki-i-specialnyy-tarif.md) |
| §7 М01–М21 | Рабочие модули (UI) | `docs/frontend/02-m01-audit.md` … `22-m21-oborudovanie.md` (22 файла: 01 — оболочка) |
| §7.1 | Комплектность модулей | [../frontend/00-arhitektura-react-fsd.md](../frontend/00-arhitektura-react-fsd.md), [../frontend/01-obolochka-i-komplektnost.md](../frontend/01-obolochka-i-komplektnost.md) |
| §8 | Связи данных (сквозные сценарии) | [09-svyazi-dannyh-produkt.md](09-svyazi-dannyh-produkt.md) |
| §9 | Доступ, cookie, legal, обращения | [10-bezopasnost-i-legal.md](10-bezopasnost-i-legal.md) |
| §10.1 | Администратор | [11-admin-operator.md](11-admin-operator.md) |
| §10.3–10.4 | Техпроект, коммерция (границы UI) | [14-tehproekt-i-ekspluataciya.md](14-tehproekt-i-ekspluataciya.md), [07](07-tarify-i-oplata.md) |
| §11 | Приёмка | [12-priemka-produkta.md](12-priemka-produkta.md) |
| §12 | Уточняемые параметры (клиент) | [13-utochneniya-interfejs.md](13-utochneniya-interfejs.md) |

## API и backend (перекрёстные ссылки)

- Обзор и домены: [`../backend/01-obzor-i-granicy-backend.md`](../backend/01-obzor-i-granicy-backend.md)
- Подписка, trial, ЮKassa: [`../backend/05-billing-tarify-podpiska.md`](../backend/05-billing-tarify-podpiska.md)
- Организации и контекст: [`../backend/04-organizacii-i-kabinet.md`](../backend/04-organizacii-i-kabinet.md)
- Изоляция и ПДн: [`../backend/30-bezopasnost-i-personalnye-dannye.md`](../backend/30-bezopasnost-i-personalnye-dannye.md)
- Внешние интеграции: [`../backend/29-integracii-vneshnie.md`](../backend/29-integracii-vneshnie.md)
- Генерация Word/Excel: [`../backend/33-generaciya-dokumentov-i-fayly.md`](../backend/33-generaciya-dokumentov-i-fayly.md)
- Приложения А–Г (справочники, импорт): [`../backend/32-spravochniki-formy-import-prilozheniya.md`](../backend/32-spravochniki-formy-import-prilozheniya.md)
- OpenAPI — артефакт кода в `working-security/backend/` после этапа 1 (см. шаблон `fastapi-architecture`)

## Критерии приёмки (обзор)

См. [12-priemka-produkta.md](12-priemka-produkta.md): публичная часть по скриншотам; полный проход М01–М21; межмодульные сценарии §8; безопасность §9.

## Финальная проверка

- [x] Все 21 модуль имеют клиентскую спецификацию в `docs/frontend/` (`02`–`22`).
- [x] В каждом MD есть экраны в терминах `src/` и ссылки на `docs/backend/` без дублирования API-описания.
- [ ] Открытые вопросы §12 отражены в [13-utochneniya-interfejs.md](13-utochneniya-interfejs.md).
- [ ] Тексты бренда и реквизиты — заглушки до данных заказчика (п. 1 ТЗ).