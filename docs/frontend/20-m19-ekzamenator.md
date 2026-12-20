# М19. Экзаменатор (ТЗ §7, расширенный)

## Цель

Банки вопросов; экзамен по QR без регистрации; мониторинг в реальном времени; результат в карточке работника.

## Требования ТЗ

- Банки А, Б, В, первая помощь, СИЗ; копия в org; импорт/экспорт Excel.
- Экзамен по списку или свободный ввод ФИО; QR на телефон.
- Настройки попыток, времени, порога; авто-проверка; live progress.
- Итог: балл | ошибки | полный разбор.
- Word/Excel ведомость, плакат QR; не заменяет протокол комиссии.

**У:** типы вопросов, однофамильцы, обрыв связи, незавершённая попытка.

## Концептуальные данные

`QuestionBank`, `ExamSession`, `ExamAttempt`, `PublicExamToken`, `QrPoster`

## Экраны и состояния (`src/`)

| Экран | Состояния |
|-------|-----------|
| `src/modules/m19/pages/QuestionBankList.tsx` | банки А/Б/В |
| `src/modules/m19/pages/ExamConstructor.tsx` | сессия, настройки |
| `src/modules/m19/pages/ExamMonitorPage.tsx` | live progress (specialist) |
| `src/pages/public/exam/ExamRunner.tsx` | QR, без логина |
| `src/modules/m19/pages/ResultsSummaryModes.tsx` | балл / ошибки / разбор |

## Контракт API (ссылки)

- [`../backend/25-modul-m19-ekzamenator.md`](../backend/25-modul-m19-ekzamenator.md)
- Публичный токен: [`../backend/30-bezopasnost-i-personalnye-dannye.md`](../backend/30-bezopasnost-i-personalnye-dannye.md)

## Критерии приёмки

QR → правильный работник; ведомость; запись в карточку М05 (§11).

## Финальная проверка

- [ ] Связь с шагом-тестом М20.