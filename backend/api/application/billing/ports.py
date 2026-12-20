"""Порты оплаты и чтения подписки. Без SQLAlchemy."""

from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Any
from uuid import UUID


class AbstractBillingService(ABC):
    """Оплата, webhook, активация и смена тарифа."""

    @abstractmethod
    async def create_payment(
        self,
        user_id: UUID,
        *,
        tariff_code: str,
        billing_period: str,
    ) -> dict[str, str]: ...

    @abstractmethod
    async def activate_pending(self, user_id: UUID) -> dict[str, str]: ...

    @abstractmethod
    async def upgrade_tariff(self, user_id: UUID, new_tariff_code: str) -> dict[str, str]: ...

    @abstractmethod
    async def handle_yookassa_webhook(self, payload: dict[str, Any]) -> dict[str, Any]: ...

    @abstractmethod
    async def complete_mock_payment(
        self,
        external_id: str,
        *,
        user_id: UUID | None = None,
    ) -> dict[str, Any]: ...


class AbstractSubscriptionService(ABC):
    """Состояние подписки и пробный период. Платёжный шлюз не нужен."""

    @abstractmethod
    async def subscription_view(self, user_id: UUID) -> dict[str, Any]: ...

    @abstractmethod
    async def start_trial(self, user_id: UUID) -> dict[str, Any]: ...

    @abstractmethod
    async def select_trial_module(self, user_id: UUID, module_code: str) -> dict[str, str]: ...
