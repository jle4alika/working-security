# Документация реализации SaaS «Охрана труда 5.5»

Репозиторий: `/home/jle4alika/PycharmProjects/working-security` (ветка `dev`).

Техническое задание: `TZ_Ohrana_truda_55_SaaS (1).docx` (версия 2.0, 07.11.2026). Канон — docx (у заказчика; путь в Telegram-кэше может меняться). Текстовый снимок `docs/_tz_extracted.txt` в репозитории **не хранится** — при необходимости извлечь заново из docx.

Функциональный ориентир — [ursot11.com/billing/](https://ursot11.com/billing/).

Backend-шаблон: `/home/jle4alika/PycharmProjects/fastapi-architecture` (`backend/README.md`, `backend/docs/ARCHITECTURE.md`, `backend/docs/ADDING_A_FEATURE.md`).

---

## Статус документов

| Статус | Значение |
|--------|----------|
| ✅ | Файл создан и актуален по ТЗ |
| 📋 | Запланирован или требует наполнения |
| 🔄 | Требует синхронизации с кодом |

---

## Корень `docs/`

| Файл | Статус | Описание |
|------|--------|----------|
| [`00-obshchaya-realizaciya.md`](./00-obshchaya-realizaciya.md) | ✅ | Цель, роли, границы SaaS, стек, этапы, риски, глоссарий, карта разделов. |
| [`README.md`](./README.md) | ✅ | Это оглавление. |

---

## `docs/product/` — продукт, витрина, кабинет, приёмка (§4–§12 ТЗ)

| Файл | Статус | Описание |
|------|--------|----------|
| [`01-obzor-i-karta-tz.md`](./product/01-obzor-i-karta-tz.md) | ✅ | Границы продукт/клиент/backend; карта ТЗ → файлы. |
| [`02-public-vitrina-tarifov.md`](./product/02-public-vitrina-tarifov.md) | ✅ | §4.1–4.2: тарифы, навигация, визуал. |
| [`03-stranicy-moduley-public.md`](./product/03-stranicy-moduley-public.md) | ✅ | §4.3: публичные страницы 21 модуля. |
| [`04-uchotnaya-zapis.md`](./product/04-uchotnaya-zapis.md) | ✅ | §5.1: регистрация, вход, восстановление. |
| [`05-kabinet-specialista.md`](./product/05-kabinet-specialista.md) | ✅ | §5.2: организации, контекст данных. |
| [`06-moya-podpiska.md`](./product/06-moya-podpiska.md) | ✅ | §5.3: «Моя подписка», помощник. |
| [`07-tarify-i-oplata.md`](./product/07-tarify-i-oplata.md) | ✅ | §6.1–6.3: матрица, пробный период, ЮKassa. |
| [`08-zayavki-i-specialnyy-tarif.md`](./product/08-zayavki-i-specialnyy-tarif.md) | ✅ | §6.4: заявки, спецтариф. |
| [`09-svyazi-dannyh-produkt.md`](./product/09-svyazi-dannyh-produkt.md) | ✅ | §8: сквозные сценарии (продуктовый взгляд). |
| [`10-bezopasnost-i-legal.md`](./product/10-bezopasnost-i-legal.md) | ✅ | §9: cookie, legal, публичные ссылки (UI). |
| [`11-admin-operator.md`](./product/11-admin-operator.md) | ✅ | §10.1: операции администратора. |
| [`12-priemka-produkta.md`](./product/12-priemka-produkta.md) | ✅ | §11: приёмка с позиции продукта. |
| [`13-utochneniya-interfejs.md`](./product/13-utochneniya-interfejs.md) | ✅ | §12: параметры **У** для клиента. |
| [`14-tehproekt-i-ekspluataciya.md`](./product/14-tehproekt-i-ekspluataciya.md) | ✅ | §10.3, эксплуатация (**У**). |

---

## `docs/backend/` — сервер, домены, API (без дублирования во frontend)

| Файл | Статус | Описание |
|------|--------|----------|
| [`00-shablon-i-integraciya.md`](./backend/00-shablon-i-integraciya.md) | ✅ | Шаблон FastAPI, интеграция в репозиторий. |
| [`01-obzor-i-granicy-backend.md`](./backend/01-obzor-i-granicy-backend.md) | ✅ | Границы backend, слои. |
| [`02-publiknye-dannye-vitrina.md`](./backend/02-publiknye-dannye-vitrina.md) | ✅ | Публичные данные витрины. |
| [`03-autentifikaciya-i-profili.md`](./backend/03-autentifikaciya-i-profili.md) | ✅ | Auth, профиль специалиста. |
| [`04-organizacii-i-kabinet.md`](./backend/04-organizacii-i-kabinet.md) | ✅ | Организации, tenancy. |
| [`05-billing-tarify-podpiska.md`](./backend/05-billing-tarify-podpiska.md) | ✅ | Тарифы, подписка. |
| [`06-zayavki-i-specialnyj-tarif.md`](./backend/06-zayavki-i-specialnyj-tarif.md) | ✅ | Заявки, спецтариф. |
| [`07-modul-m01-audit.md`](./backend/07-modul-m01-audit.md) … [`27-modul-m21-oborudovanie.md`](./backend/27-modul-m21-oborudovanie.md) | ✅ | М01–М21: сущности, application, API. |
| [`28-obshchie-svyazi-dannyh.md`](./backend/28-obshchie-svyazi-dannyh.md) | ✅ | §8.1–8.2: межмодульные потоки. |
| [`29-integracii-vneshnie.md`](./backend/29-integracii-vneshnie.md) | ✅ | 1С, ФГИС, LLM, embed. |
| [`30-bezopasnost-i-personalnye-dannye.md`](./backend/30-bezopasnost-i-personalnye-dannye.md) | ✅ | §9: tenant, токены, ПДн. |
| [`31-admin-operacii.md`](./backend/31-admin-operacii.md) | ✅ | §10.1: админ API. |
| [`32-spravochniki-formy-import-prilozheniya.md`](./backend/32-spravochniki-formy-import-prilozheniya.md) | ✅ | Приложения А–Г. |
| [`33-generaciya-dokumentov-i-fayly.md`](./backend/33-generaciya-dokumentov-i-fayly.md) | ✅ | Word/Excel/XML, хранение. |
| [`34-priemka-backend.md`](./backend/34-priemka-backend.md) | ✅ | §11: серверные сценарии приёмки. |
| [`35-parametry-utochneniya-backend.md`](./backend/35-parametry-utochneniya-backend.md) | ✅ | §12: **У** на стороне API. |

**Журнал и аудит кода (актуально при доработке backend):**

| Файл | Статус | Описание |
|------|--------|----------|
| [`zhurnal-realizacii.md`](./backend/zhurnal-realizacii.md) | 🔄 | Что уже сделано в коде, статусы этапов. |
| [`audit-dorabotki.md`](./backend/audit-dorabotki.md) | ✅ | Реестр **R-001…R-018** (приоритеты P0–P3). |
| [`shablony-dokumentov-integraciya.md`](./backend/shablony-dokumentov-integraciya.md) | ✅ | Подключение Word/Excel-шаблонов, `TemplateRegistry`. |
| [`karta-openapi.md`](./backend/karta-openapi.md) | 🔄 | Карта ручек ↔ домены. |
| [`lokalnaya-proverka.md`](./backend/lokalnaya-proverka.md) | 🔄 | Протокол локальной проверки. |
| [`integraciya-yookassa.md`](./backend/integraciya-yookassa.md) | ✅ | Mock vs prod, webhook HMAC. |
| [`handoff-frontend.md`](./backend/handoff-frontend.md) | 🔄 | Контракт API для UI. |
| [`mvp-handoff-checklist.md`](./backend/mvp-handoff-checklist.md) | 🔄 | MVP handoff §4–§11: env, seed, smoke, Postman. |
| [`34-priemka-backend.md`](./backend/34-priemka-backend.md) | 🔄 | §11, smoke `run_acceptance_smoke.sh`. |
| [`plan-m04-polnyj-sostav.md`](./backend/plan-m04-polnyj-sostav.md) | 🔄 | Состав ZIP М04, этапы. |
| [`ostatok-i-istochniki-materialov.md`](./backend/ostatok-i-istochniki-materialov.md) | ✅ | Остаток ТЗ, найденные материалы, что положить для демо. |
| [`ai-rag-pamyat.md`](./backend/ai-rag-pamyat.md) | ✅ | RAG, память и ingest учебного чата М20. |
| [`ai-rag-datasety.md`](./backend/ai-rag-datasety.md) | ✅ | Аудит и выбор HF-датасетов для RAG М20. |
| [`postman-collection.json`](./postman-collection.json) | 🔄 | Скелет коллекции API (v2.1); v3 — `backend/postman/collections/working-security-api/`. |

---

## `docs/frontend/` — React + FSD: оболочка и модули М01–М21 (§7, §7.1)

| Файл | Статус | Модуль | Описание |
|------|--------|--------|----------|
| [`00-arhitektura-react-fsd.md`](./frontend/00-arhitektura-react-fsd.md) | ✅ | техпроект | **React**, FSD, react-icons, framer-motion, API-слой. |
| [`01-obolochka-i-komplektnost.md`](./frontend/01-obolochka-i-komplektnost.md) | ✅ | §7.1 | Оболочка кабинета, комплектность, entitlements. |
| [`02-m01-audit.md`](./frontend/02-m01-audit.md) | ✅ | М01 | Чек-лист, офлайн, Word, ссылка руководителю. |
| [`03-m02-predpisaniya.md`](./frontend/03-m02-predpisaniya.md) | ✅ | М02 | Ступени, предписания, журналы. |
| [`04-m03-instrukcii.md`](./frontend/04-m03-instrukcii.md) | ✅ | М03 | Инструкции по должностям. |
| [`05-m04-paket-dokumentov.md`](./frontend/05-m04-paket-dokumentov.md) | ✅ | М04 | Пакет документов организации. |
| [`06-m05-rabotniki-obuchenie.md`](./frontend/06-m05-rabotniki-obuchenie.md) | ✅ | М05 | Реестр, инструктажи, Минтруд. |
| [`07-m06-programmy-stazhirovki.md`](./frontend/07-m06-programmy-stazhirovki.md) | ✅ | М06 | Программы, стажировки, квест-карты. |
| [`08-m07-tabel.md`](./frontend/08-m07-tabel.md) | ✅ | М07 | Т-13, графики, 1С. |
| [`09-m08-medosmotry.md`](./frontend/09-m08-medosmotry.md) | ✅ | М08 | Кампании, направления, СФР. |
| [`10-m09-privivki.md`](./frontend/10-m09-privivki.md) | ✅ | М09 | Календарь прививок. |
| [`11-m10-profriiski.md`](./frontend/11-m10-profriiski.md) | ✅ | М10 | Матрица рисков. |
| [`12-m11-sout.md`](./frontend/12-m11-sout.md) | ✅ | М11 | СОУТ, 1-Т, ФГИС. |
| [`13-m12-siz.md`](./frontend/13-m12-siz.md) | ✅ | М12 | Нормы и выдача СИЗ. |
| [`14-m13-proisshestviya.md`](./frontend/14-m13-proisshestviya.md) | ✅ | М13 | НС, микротравмы. |
| [`15-m14-naryady-dopuski.md`](./frontend/15-m14-naryady-dopuski.md) | ✅ | М14 | Наряды-допуски. |
| [`16-m15-pult.md`](./frontend/16-m15-pult.md) | ✅ | М15 | Пульт, индекс, дела. |
| [`17-m16-plan-meropriyatiy.md`](./frontend/17-m16-plan-meropriyatiy.md) | ✅ | М16 | План и бюджет. |
| [`18-m17-sfr.md`](./frontend/18-m17-sfr.md) | ✅ | М17 | Возмещение из СФР. |
| [`19-m18-3d-karta.md`](./frontend/19-m18-3d-karta.md) | ✅ | М18 | 3D-карта (расширенный). |
| [`20-m19-ekzamenator.md`](./frontend/20-m19-ekzamenator.md) | ✅ | М19 | Экзаменатор, QR. |
| [`21-m20-uchebnyj-chatbot.md`](./frontend/21-m20-uchebnyj-chatbot.md) | ✅ | М20 | Учебный чат-бот. |
| [`22-m21-oborudovanie.md`](./frontend/22-m21-oborudovanie.md) | ✅ | М21 | Оборудование, испытания. |

---

## Порядок чтения для нового участника

1. [`00-obshchaya-realizaciya.md`](./00-obshchaya-realizaciya.md)
2. Frontend: [`frontend/00-arhitektura-react-fsd.md`](./frontend/00-arhitektura-react-fsd.md); backend: [`backend/00-shablon-i-integraciya.md`](./backend/00-shablon-i-integraciya.md)
3. [`product/07-tarify-i-oplata.md`](./product/07-tarify-i-oplata.md) и [`product/05-kabinet-specialista.md`](./product/05-kabinet-specialista.md)
4. [`product/09-svyazi-dannyh-produkt.md`](./product/09-svyazi-dannyh-produkt.md) и [`backend/28-obshchie-svyazi-dannyh.md`](./backend/28-obshchie-svyazi-dannyh.md)
5. Профильный модуль: пара `frontend/NN-m..` + `backend/NN-modul-m..`
6. [`product/12-priemka-produkta.md`](./product/12-priemka-produkta.md) и [`backend/34-priemka-backend.md`](./backend/34-priemka-backend.md)
7. При работе с кодом backend: [`backend/audit-dorabotki.md`](./backend/audit-dorabotki.md) → [`backend/shablony-dokumentov-integraciya.md`](./backend/shablony-dokumentov-integraciya.md)

---

## Соглашения

- Документы на **русском**; ссылки на код — от корня `working-security` или абсолютные пути к шаблону backend.
- Параметры **У** — в [`product/13-utochneniya-interfejs.md`](./product/13-utochneniya-interfejs.md) и [`backend/35-parametry-utochneniya-backend.md`](./backend/35-parametry-utochneniya-backend.md).
- Frontend: **только React + FSD**; иконки **react-icons**, анимации **framer-motion** — см. [`frontend/00-arhitektura-react-fsd.md`](./frontend/00-arhitektura-react-fsd.md).
- Спецификации модулей описывают UI в терминах слоёв FSD и ссылаются на backend **без** копирования контрактов API.
- Коммиты в git — только по запросу заказчика.