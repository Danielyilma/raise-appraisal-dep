import datetime
from typing import Any

import jwt
from app.core.services.user_services.exceptions import InvalidCredentialsError
from fastapi.security import OAuth2PasswordBearer

from app.config import MySettings

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/v1/users/login")


def generate_new_token(
    data: dict[str, Any],
    expires_delta: datetime.timedelta | None = None,
) -> str:
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.datetime.now(datetime.UTC) + expires_delta
    else:
        expire = datetime.datetime.now(datetime.UTC) + datetime.timedelta(
            minutes=MySettings.ACCESS_TOKEN_EXPIRE_MINUTES,
        )
    to_encode.update({"exp": expire})
    return jwt.encode(to_encode, MySettings.JWT_SECRET, algorithm=MySettings.ALGORITHM)


def decode_token(token: str) -> dict[str, Any]:
    try:
        return jwt.decode(
            token,
            MySettings.JWT_SECRET,
            algorithms=[MySettings.ALGORITHM],
        )
    except jwt.PyJWTError as e:
        raise InvalidCredentialsError(message=f"Invalid token: {e!s}") from e
