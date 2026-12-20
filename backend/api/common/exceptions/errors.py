"""Доменные/общие ошибки приложения (не HTTP)."""

from __future__ import annotations


class NotFoundError(Exception):
    """Сущность не найдена."""


class AppError(Exception):
    """Базовая ошибка приложения."""

    status_code: int = 400


class ForbiddenError(AppError):
    """Нет доступа к ресурсу."""

    status_code = 403


class ServiceUnavailableError(AppError):
    """Внешний сервис или очередь недоступны."""

    status_code = 503
