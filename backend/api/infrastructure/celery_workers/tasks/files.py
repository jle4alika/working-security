"""Фоновые задачи для файлов (сжатие фото и т.д.)."""

from __future__ import annotations

from core.logging import get_logger
from infrastructure.celery_workers.celery_app import celery_app

logger = get_logger(__name__)


@celery_app.task(name="files.compress_image")
def compress_image(file_id: str) -> str:
    """
    Сжатие изображения по id записи `files`.

    TODO: загрузка из LocalFileStorage, PIL resize/optimize, обновление size_bytes.
    """
    logger.info("files.compress_image stub file_id=%s", file_id)
    return "stub_ok"
