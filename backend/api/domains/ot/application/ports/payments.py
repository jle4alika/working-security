"""Порты оплаты (§29); реализация контракта — в infrastructure.payments."""

from common.ports.payments import AbstractPaymentGateway, PaymentCreationResult

__all__ = ["AbstractPaymentGateway", "PaymentCreationResult"]
