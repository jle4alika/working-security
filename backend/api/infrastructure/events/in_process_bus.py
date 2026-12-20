"""In-process шина событий (fallback без RabbitMQ)."""

from __future__ import annotations

import asyncio
from collections import defaultdict
from collections.abc import Awaitable, Callable
from typing import Any

from core.logging import get_logger

logger = get_logger(__name__)

EventHandler = Callable[[dict[str, Any]], Awaitable[None] | None]


class InProcessEventBus:
    def __init__(self) -> None:
        self._handlers: dict[str, list[EventHandler]] = defaultdict(list)
        self._history: list[tuple[str, dict[str, Any]]] = []

    def subscribe(self, event_type: str, handler: EventHandler) -> None:
        self._handlers[event_type].append(handler)

    def clear(self) -> None:
        self._handlers.clear()
        self._history.clear()

    @property
    def history(self) -> list[tuple[str, dict[str, Any]]]:
        return list(self._history)

    async def dispatch(self, event_type: str, payload: dict[str, Any]) -> None:
        self._history.append((event_type, payload))
        for handler in self._handlers.get(event_type, []):
            try:
                result = handler(payload)
                if asyncio.iscoroutine(result):
                    await result
            except Exception:
                logger.exception("in-process handler failed event_type=%s", event_type)


_bus = InProcessEventBus()


def get_in_process_bus() -> InProcessEventBus:
    return _bus


def reset_in_process_bus_for_tests() -> InProcessEventBus:
    _bus.clear()
    from infrastructure.events.cockpit_handlers import register_cockpit_event_handlers

    import infrastructure.events.cockpit_handlers as cockpit_handlers

    cockpit_handlers._handlers_registered = False
    register_cockpit_event_handlers()
    return _bus
