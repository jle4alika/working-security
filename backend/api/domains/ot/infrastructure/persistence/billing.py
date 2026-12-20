"""Совместимый импорт оплаты. Класс живёт рядом, в infrastructure."""

from domains.ot.infrastructure.persistence.billing_application import BillingApplication

__all__ = ["BillingApplication"]
