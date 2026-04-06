import logging
from typing import cast

from fastapi import FastAPI, HTTPException, Request, Response
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from app.core.domain.commons.exceptions import BaseExceptionError

_log = logging.getLogger(__name__)


def register_exception_handlers(app: FastAPI) -> FastAPI:
    app.add_exception_handler(BaseExceptionError, base_exception_handler)
    return app


def base_exception_handler(request: Request, exc: Exception) -> Response:
    exc = cast(BaseExceptionError, exc)
    logger = getattr(request.state, "logger", _log)
    logger.error("Base Exception Occuered", exc_info=(type(exc), exc, exc.__traceback__))
    return JSONResponse(
        media_type="application/json",
        content={"error": exc.message},
        status_code=exc.status_code,
    )