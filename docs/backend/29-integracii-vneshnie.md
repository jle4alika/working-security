# Внешние интеграции

**ТЗ:** §8.2, §6.3, §7 (1С, Минтруд, ФГИС, видео, LLM).

## Матрица

| Интеграция | Слой | Модуль | Примечание |
|------------|------|--------|------------|
| ЮKassa | `infrastructure/billing/yookassa` | billing | webhook idempotent |
| Импорт 1С Excel (табель) | `infrastructure/importers/zup_timesheet` | М07 | не постоянный sync |
| Импорт 1С (реестр работников) | `infrastructure/importers/zup_employees` | М05 | job `employee_import_jobs`, парсер stub |
| Реестр Минтруда | importer/exporter | М05 | обратная загрузка рег. номеров |
| XML ФГИС СОУТ | exporter | М11 | **не** автoотправка |
| Почта | smtp | auth, billing, leads | |
| GigaChat / YandexGPT | llm adapter | М20 | черновики, DPA У |
| RuTube / VK / YouTube | URL validation only | М20 | без хостинга видео |
| Эксперт «МАКС» | CRM вне scope | М05/подписка | человек, не API |

## Порты application

```text
AbstractPaymentGateway
AbstractTimesheetImportParser
AbstractMintrudRegistry
AbstractFgisXmlExporter
AbstractLlmDraftService
```

Реализации в `infrastructure`, моки в unit-тестах.

## Файловое хранилище

Object storage (S3-совместимое): пакеты М04, фото аудита, паспорта М21. Выдача через signed URL с проверкой прав §9.1.

## Очереди

Длительный импорт СОУТ / пакет документов — Celery + статус job в БД.

## Postman / OpenAPI

Коллекции по доменам:

- `auth`, `billing`, `organizations`
- `imports/timesheet-1c`, `imports/sout`, `imports/employees`
- `exports/mintrud`, `exports/fgis`

Скелет: `docs/postman-collection.json` (импорт v2.1); git-native v3 — `backend/postman/collections/working-security-api/`.

Контракт webhook ЮKassa — отдельный пример с подписью и (в prod) сверкой `get_payment`.

## Безопасность

Секреты только `.env`; webhook IP allowlist по возможности.