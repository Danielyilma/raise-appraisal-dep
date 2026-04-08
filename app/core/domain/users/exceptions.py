from app.core.domain.commons.exceptions import BaseExceptionError


class UserNotFoundError(BaseExceptionError):
    def __init__(self, message: str = "User not found") -> None:
        super().__init__(message=message, status_code=404)
