# Регистрация, вход, восстановление, профиль

**ТЗ:** §5.1, §9.3–9.4 (согласия при регистрации), §11 (регистрация/восстановление).

## База шаблона

Расширить `domains/users`:

- fastapi-users: JWT + cookie (как в шаблоне).
- `UserManager`: правила пароля §5.1 (≥8, не только цифры, не common password, не похож на ФИО/email).
- Расширенная таблица профиля: ФИО, должность, день/месяц рождения (без года), флаги согласий.

## Новый домен `domains/consents`

| Сущность | Назначение |
|----------|------------|
| `ConsentRecord` | тип (политика, оферта, поручение, рассылка…), версия документа, accepted_at, ip |
| `CaptchaChallenge` | одноразовая проверка 5 цифр на регистрацию/заявку |

Captcha: infrastructure (Redis + генерация изображения) или внешний сервис — решение в техпроекте; контракт API единый для регистрации и заявок.

## API (план)

| Метод | Путь | Примечание |
|-------|------|------------|
| POST | `/api/v1/auth/register` | + body: ФИО, должность, consents[], optional birth_dm, captcha_token |
| POST | `/api/v1/auth/jwt/login` | шаблон |
| POST | `/api/v1/auth/forgot-password` | ссылка 1 час |
| GET/PATCH | `/api/v1/users/me` | профиль, согласия, день рождения |
| POST | `/api/v1/users/me/assistant-settings` | удаление/изменение ДР для помощника (У) |

**Не реализовывать:** вход по телефону, OAuth, приглашения сотрудников (§5.1).

## Восстановление пароля

- Application: `RequestPasswordReset` → SMTP (шаблон `infrastructure/smtp`).
- Токен одноразовый, TTL 3600 с, хранение в Redis или БД.

## Слой ошибок

- `InvalidPasswordError`, `WeakPasswordError` — domain → fastapi-users ACL.
- `CaptchaFailedError` — `AppError` 400.

## Миграции

- `user_profiles`, `consent_records`, индексы по user_id.
- Справочник `legal_document_versions` (slug, version, url) для привязки согласий.

## Тесты

- Регистрация без обязательных согласий → 422/400.
- Пароль «12345678» отклоняется.
- Forgot-password: токен истекает через час.

## Зависимости

- Документы юридических текстов — CMS или статика; API только version id.
- Далее: `04-organizacii-i-kabinet.md`, `05-billing-tarify-podpiska.md`.