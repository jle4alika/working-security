from __future__ import annotations

from unittest.mock import AsyncMock, patch
from uuid import uuid4

import pytest

from core.config import settings
from infrastructure.events.domain_publisher import publish_domain_event
from infrastructure.events.in_process_bus import reset_in_process_bus_for_tests
from infrastructure.rabbitmq.queue_names import QUEUE_INCIDENT_CREATED


@pytest.mark.asyncio
async def test_publish_domain_event_uses_in_process_when_events_disabled(monkeypatch) -> None:
    monkeypatch.setattr(settings, "EVENTS_ENABLED", False)
    bus = reset_in_process_bus_for_tests()
    await publish_domain_event(QUEUE_INCIDENT_CREATED, {"case_id": str(uuid4())})
    assert len(bus.history) == 1
    assert bus.history[0][0] == QUEUE_INCIDENT_CREATED


@pytest.mark.asyncio
async def test_publish_domain_event_falls_back_on_rabbit_failure(monkeypatch) -> None:
    monkeypatch.setattr(settings, "EVENTS_ENABLED", True)
    bus = reset_in_process_bus_for_tests()
    with patch(
        "infrastructure.events.domain_publisher._try_rabbit_publish",
        new=AsyncMock(return_value=False),
    ):
        await publish_domain_event(QUEUE_INCIDENT_CREATED, {"case_id": str(uuid4())})
    assert len(bus.history) == 1
