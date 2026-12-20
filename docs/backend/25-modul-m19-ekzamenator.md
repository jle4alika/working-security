# М19 — Экзаменатор (расширенный)

**ТЗ:** §7 М19, §8.1, §11 (QR).

## Домен `domains/exams`

### Сущности

- `QuestionBank`, `Question`, `ExamSession`, `ExamAttempt`.
- `PublicExamToken`, `QrPoster`.

### Application

- Банки А/Б/В, копия в org, import/export Excel.
- Экзамен по списку или свободный вход ФИО; QR без регистрации.
- Настройки попыток, порог, realtime progress (websocket или polling).
- Результат в карточку работника; ведомость Word/Excel.

### API

| Auth | Ручки |
|------|-------|
| Specialist | banks, sessions, settings |
| Public | `/api/v1/public/exams/{token}/start` |

### Связи

`employees`, М20 итоги.

### У

Типы вопросов, обрыв связи, однофамильцы — attempt matching rules.