# domains/

Здесь остаются два пакета, которые уже собраны и не режутся на фичи в этом заходе:

- `users/` — аккаунт и fastapi-users. Слои внутри пакета: `domain` → `application` → `infrastructure`.
- `ot/` — ORM-модели продукта и SQL-адаптеры. Это infrastructure, не 21 домен.

Новые правила, сценарии и HTTP кладутся в слои луковицы, не в `domains/<фича>/`. Куда именно: [`docs/backend/onion-sloi.md`](../../../docs/backend/onion-sloi.md).
