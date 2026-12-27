# М20 — Учебный чат-бот (расширенный)

**ТЗ:** §7 М20, §8.1.

## Домен `domains/chatbot_courses`

### Сущности

- `Course`, `Lesson`, `Step` (текст, media, вопрос, тест из М19).
- `CoursePublication`, `LearnerProgress`.
- `PublicCourseLink`, `QrGroupSheet`.

### Application

- Конструктор порядка шагов, preview, publish.
- Вход: ФИО/табельный или кабинет; кнопки ответов; сохранение шага при обрыве.
- Копия курса в другую org/группу.
- Интеграция GigaChat/YandexGPT: черновики **скрыты** до approve специалиста.

### API

Specialist: CRUD courses, AI draft request, publish, preview `POST …/chatbot_courses/{id}/messages`.
Public: `/api/v1/public/courses/{token}/messages` (state machine диалога).
RAG/память/поиск: [`ai-rag-pamyat.md`](ai-rag-pamyat.md). Датасеты: [`ai-rag-datasety.md`](ai-rag-datasety.md). В ответе чата: `agent_status`, `steps[]`, `citations[]`.

### Infrastructure

- Video: только embed URL (RuTube/VK/YouTube).
- LLM adapter в infrastructure, API keys в secrets.

### Связи

Результаты → `exams`, `employees`.