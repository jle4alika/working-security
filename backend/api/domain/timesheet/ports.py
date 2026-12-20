"""Порты межмодульного обмена с табелем (§8, docs/backend/28)."""

from __future__ import annotations

from datetime import date
from typing import Protocol
from uuid import UUID


class TimesheetQueryPort(Protocol):
    """Даты неявки/блокировки обучения — из табеля М07 (read-only)."""

    async def employee_absent_on(
        self, organization_id: UUID, employee_id: UUID, on_date: date
    ) -> bool:
        """True, если работник отмечен как отсутствующий в табеле на дату."""
