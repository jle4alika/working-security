from fastapi import Request
from fastapi.responses import JSONResponse

from common.exceptions.errors import AppError, ForbiddenError, NotFoundError
from core.logging import get_logger

logger = get_logger(__name__)


async def not_found_handler(request: Request, exc: NotFoundError) -> JSONResponse:
    return JSONResponse(
        status_code=404,
        content={"detail": str(exc) or "Not found"},
    )


async def forbidden_handler(request: Request, exc: ForbiddenError) -> JSONResponse:
    return JSONResponse(
        status_code=403,
        content={"detail": str(exc) or "Forbidden"},
    )


async def app_error_handler(request: Request, exc: AppError) -> JSONResponse:
    code = getattr(exc, "status_code", 400)
    content: dict[str, object] = {"detail": str(exc) or "Application error"}
    row_errors = getattr(exc, "errors", None)
    if row_errors:
        content["errors"] = row_errors
    return JSONResponse(status_code=code, content=content)


async def global_500_handler(request: Request, exc: Exception) -> JSONResponse:
    """Глобальный обработчик непредвиденных ошибок."""
    logger.error(
        "unhandled_error",
        path=str(request.url.path),
        error=str(exc),
        exc_info=True,
    )
    return JSONResponse(
        status_code=500,
        content={"detail": "Внутренняя ошибка сервера. Пожалуйста, попробуйте позже."},
    )
