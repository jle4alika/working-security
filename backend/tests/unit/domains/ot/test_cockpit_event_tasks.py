"""Пульт: задачи из доменных событий."""

from __future__ import annotations

from unittest.mock import AsyncMock, MagicMock
from uuid import uuid4

import pytest

from domains.ot.infrastructure.models import CockpitSnapshotModel
from domains.ot.infrastructure.persistence.cockpit_read_model import append_event_task


@pytest.mark.asyncio
async def test_append_event_task_deduplicates_by_id(monkeypatch) -> None:
    user_id = uuid4()
    case_id = uuid4()
    snap = CockpitSnapshotModel(user_id=user_id, global_index=0, directions={}, event_tasks=[])
    session = AsyncMock()

    async def _get_snap(_session, _uid):
        return snap

    from domains.ot.infrastructure.persistence import cockpit_read_model as mod

    monkeypatch.setattr(mod, "get_or_create_snapshot", AsyncMock(side_effect=_get_snap))

    task = {
        "id": str(case_id),
        "kind": "incident",
        "title": "Происшествие",
        "status": "open",
    }
    await append_event_task(session, user_id=user_id, task=task)
    assert len(snap.event_tasks) == 1
    await append_event_task(session, user_id=user_id, task=task)
    assert len(snap.event_tasks) == 1
