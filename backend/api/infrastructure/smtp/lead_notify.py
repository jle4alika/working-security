"""Уведомление оператора о публичной заявке."""

from __future__ import annotations

from core.config import settings
from core.logging import get_logger
from infrastructure.smtp.repository import AbstractSmtpRepository

logger = get_logger(__name__)


def operator_notify_email() -> str:
    configured = (settings.smtp.OPERATOR_EMAIL or "").strip()
    if configured:
        return configured
    return (settings.smtp.FROM_EMAIL or "").strip()


async def notify_operator_about_lead(
    smtp: AbstractSmtpRepository,
    *,
    kind: str,
    lead_id: str,
    contact_email: str,
    details: str = "",
) -> None:
    """Письмо оператору. При SMTP_ENABLED=false репозиторий только пишет лог."""
    recipient = operator_notify_email()
    subject = f"Новая заявка ({kind})"
    body_lines = [
        f"Тип: {kind}",
        f"ID: {lead_id}",
        f"Email заявителя: {contact_email}",
    ]
    if details.strip():
        body_lines.append(details.strip())
    body = "\n".join(body_lines) + "\n"
    if not recipient:
        logger.info(
            "Lead operator notify skipped: no recipient kind=%s id=%s email=%s",
            kind,
            lead_id,
            contact_email,
        )
        return
    try:
        await smtp.send(to=recipient, subject=subject, body=body)
    except Exception:
        logger.exception(
            "Lead operator notify failed kind=%s id=%s to=%s",
            kind,
            lead_id,
            recipient,
        )
