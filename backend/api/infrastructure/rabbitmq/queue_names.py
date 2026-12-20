"""Имена exchange/очередей RabbitMQ."""

from __future__ import annotations

API_EXCHANGE = "fastapi.api"
QUEUE_MESSAGE_CREATE = "fastapi.message.create"
QUEUE_SUBSCRIPTION_ACTIVATED = "fastapi.subscription.activated"
QUEUE_INCIDENT_CREATED = "fastapi.incident.created"
QUEUE_WORK_PERMIT_ISSUED = "fastapi.work_permit.issued"
