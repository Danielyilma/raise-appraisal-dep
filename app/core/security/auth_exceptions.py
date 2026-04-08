from app.core.domain.commons.exceptions import BaseExceptionError


class InvalidTokenError(BaseExceptionError):
    def __init__(self, message: str = "Invalid token") -> None:
        super().__init__(message=message, status_code=401)


class AccessTokenExpiredError(BaseExceptionError):
    def __init__(self, message: str = "Token has expired") -> None:
        super().__init__(message=message, status_code=401)


class OTPValidationError(BaseExceptionError):
    def __init__(self, *, status_code: int = 401, message: str = "Invalid token") -> None:
        super().__init__(message=message, status_code=status_code)


class InvalidCredentialsError(BaseExceptionError):
    def __init__(self, message: str = "Invalid phone number or password") -> None:
        super().__init__(message=message, status_code=401)
