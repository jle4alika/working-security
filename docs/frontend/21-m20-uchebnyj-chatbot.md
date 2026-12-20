# М20. Учебный чат-бот (ТЗ §7, расширенный)

## Цель

Конструктор курсов (drag-and-drop); публикация; вход работника по ФИО/таб.№ или QR; итоги в экзаменаторе/карточке.

## Требования ТЗ

- Блоки: текст, изображение, видео (RuTube/VK/YouTube) или файл, вопрос с пояснением, тест Экзаменатора.
- Предпросмотр; общие/персональные ссылки и QR; групповой лист A4.
- Кнопочный диалог; сохранение шага при прерывании.
- Копия курса в другую org/группу; светлая/тёмная тема на устройствах работника.
- GigaChat/YandexGPT — **черновики уроков**, скрыты до проверки специалистом.

**У:** аккаунт генератора, ПДн в запросах, правка опубликованного курса.

## Концептуальные данные

`Course`, `LessonStep`, `CoursePublication`, `LearnerProgress`, `AiDraft` (hidden)

## Экраны и состояния (`src/`)

| Экран | Состояния |
|-------|-----------|
| `src/modules/m20/pages/CourseBuilderPage.tsx` | DnD, `draft` |
| `src/modules/m20/pages/CoursePreview.tsx` | предпросмотр |
| `src/modules/m20/pages/PublicationLinksPage.tsx` | QR, групповой лист |
| `src/pages/public/learn/LearnChatPage.tsx` | кнопочный диалог |
| `src/modules/m20/features/AiDraftReviewPanel.tsx` | approve черновика |

## Контракт API (ссылки)

- [`../backend/26-modul-m20-uchebnyj-chatbot.md`](../backend/26-modul-m20-uchebnyj-chatbot.md)
- LLM, embed: [`../backend/29-integracii-vneshnie.md`](../backend/29-integracii-vneshnie.md)

## Критерии приёмки

Курс по QR; Excel результатов; черновик LLM не виден работнику (§11).

## Финальная проверка

- [ ] Видео только из перечисленных источников (§8.2).