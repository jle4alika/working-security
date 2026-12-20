"""Публикация доменных событий: RabbitMQ + in-process fallback."""

from __future__ import annotations

import json
from typing import Any

from core.config import settings
from core.logging import get_logger
from infrastructure.events.in_process_bus import get_in_process_bus
from infrastructure.rabbitmq.base import BasicRMQPublisher
from infrastructure.rabbitmq.queue_names import API_EXCHANGE

logger = get_logger(__name__)


async def _try_rabbit_publish(queue_name: str, payload: dict[str, Any]) -> bool:
    try:
        async with BasicRMQPublisher(
            queue_name=queue_name,
            exchange=API_EXCHANGE,
            exchange_type="direct",
        ) as publisher:
            await publisher.publish_message(json.dumps(payload, default=str))
        return True
    except Exception:
        logger.exception("RabbitMQ publish failed queue=%s", queue_name)
        return False


async def publish_domain_event(queue_name: str, payload: dict[str, Any]) -> None:
    """
    EVENTS_ENABLED=true: RabbitMQ, при ошибке — in-process.
    EVENTS_ENABLED=false: только in-process (dev/тесты без брокера).
    """
    envelope = {"event_type": queue_name, **payload}
    delivered = False
    if settings.EVENTS_ENABLED:
        delivered = await _try_rabbit_publish(queue_name, envelope)
    if not delivered:
        await get_in_process_bus().dispatch(queue_name, envelope)
