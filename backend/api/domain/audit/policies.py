"""Политики М01 (варианты из приложения В / конфиг rules)."""

from __future__ import annotations

from datetime import UTC, datetime
from typing import Any


class SyncConflictPolicy:
    """
      Разрешение конфликтов офлайн-синхронизации проверок.

      Режим по умолчанию: **last-write-wins** — сравниваются метки времени входящего
      payload (`updated_at`, ISO-8601 или unix-секунды) и серверного `updated_at` строки
      `audit_inspections`.

      Если у входящего нет метки, а на сервере запись уже есть — **server_kept**
      (клиент не затирает более новую серверную версию).

      Если меток нет у обоих — изменения принимаются (новая или ещё не версионированная запись).

    settings key (будущее): `audit.sync_conflict_mode` = `last_write_wins` | `server_wins`.
      При `server_wins` входящие изменения отклоняются, если запись уже есть на сервере.
    """

    LAST_WRITE_WINS = "last_write_wins"
    SERVER_WINS = "server_wins"

    def __init__(self, mode: str = LAST_WRITE_WINS) -> None:
        self.mode = mode

    def should_apply_incoming(
        self,
        *,
        incoming: dict[str, Any],
        server_updated_at: datetime | None,
    ) -> bool:
        if self.mode == self.SERVER_WINS and server_updated_at is not None:
            return False
        incoming_ts = _parse_timestamp(incoming.get("updated_at"))
        if incoming_ts is None and server_updated_at is not None:
            return False
        if incoming_ts is None or server_updated_at is None:
            return True
        return incoming_ts >= _as_utc_naive(server_updated_at)


default_sync_conflict_policy = SyncConflictPolicy()


def _parse_timestamp(value: Any) -> datetime | None:
    if value is None:
        return None
    if isinstance(value, (int, float)):
        return datetime.fromtimestamp(float(value), tz=UTC).replace(tzinfo=None)
    if isinstance(value, str):
        text = value.strip()
        if not text:
            return None
        if text.endswith("Z"):
            text = text[:-1] + "+00:00"
        try:
            parsed = datetime.fromisoformat(text)
            return _as_utc_naive(parsed)
        except ValueError:
            return None
    return None


def _as_utc_naive(dt: datetime) -> datetime:
    if dt.tzinfo is not None:
        return dt.astimezone(UTC).replace(tzinfo=None)
    return dt
