from __future__ import annotations


class AuthError(Exception):
    def __init__(self, message: str) -> None:
        super().__init__(message)
        self.message = message


class InvalidTokenError(AuthError):
    pass


class ExpiredTokenError(AuthError):
    pass

