from __future__ import annotations

from app.core.domain.commons.exceptions import BaseExceptionError


class EmailExistsError(BaseExceptionError):
    def __init__(self, message: str = "EMAIL_EXISTS") -> None:
        super().__init__(message=message, status_code=409)


class InvalidCredentialsError(BaseExceptionError):
    def __init__(self, message: str = "INVALID_CREDENTIALS") -> None:
        super().__init__(message=message, status_code=401)
