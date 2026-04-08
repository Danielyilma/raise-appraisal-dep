from __future__ import annotations

from typing import Annotated, Any
from uuid import UUID
import jwt

from app.config import MySettings
from app.core.domain.subscription.protocols import SubscriptionRepositoryInterface
from app.core.domain.users.exceptions import UserNotFoundError
from app.core.security.auth_exceptions import AccessTokenExpiredError, InvalidTokenError
from app.core.security.jwt import oauth2_scheme
from app.core.services.subscription_services.exceptions import StripeNotConfiguredError
from app.core.services.transactions.exceptions import WebhookConfigError
import stripe
from fastapi import Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.domain.users.protocols import UserRepositoryInterface
from app.core.domain.users.entities import User
from app.persistence.sqlalchemy.dependencies import get_db_router
from app.persistence.sqlalchemy.repositories.user_repository import get_user_repository
from app.persistence.sqlalchemy.repositories.transaction_repository import (
    get_referrer_repository,
    get_transaction_repository,
)
from app.persistence.sqlalchemy.repositories.subscription_repository import (
    get_subscription_repository,
)
from app.core.domain.transactions.protocols import (
    ReferrerRepositoryInterface,
    TransactionRepositoryInterface,
)


async def user_repo_dependency(
    db_session: Annotated[AsyncSession, Depends(get_db_router)],
) -> UserRepositoryInterface[AsyncSession]:
    return await get_user_repository(db_session)


async def get_current_user_id(
    token: Annotated[str | None, Depends(oauth2_scheme)],
) -> UUID:
    if token:
        try:
            payload = jwt.decode(
                token,
                MySettings.JWT_SECRET,
                algorithms=[MySettings.ALGORITHM],
            )
            if "sub" not in payload:
                raise jwt.InvalidTokenError("Token payload missing 'sub' claim")
            return UUID(str(payload["sub"]))
        except InvalidTokenError:
            raise
        except jwt.ExpiredSignatureError as e:
            raise AccessTokenExpiredError("Token has expired") from e
        except jwt.InvalidTokenError as e:
            raise InvalidTokenError(f"Invalid token: {e!s}") from e
        except jwt.PyJWTError as e:
            raise InvalidTokenError(f"JWT error: {e!s}") from e
        except ValueError as e:
            raise InvalidTokenError(f"Invalid UUID format in token: {e!s}") from e
        except Exception as e:
            raise InvalidTokenError(f"Unexpected error during token validation: {e!s}") from e

    raise HTTPException(
        status_code=401,
        detail=(
            "Missing authentication: send Authorization Bearer token, "
        ),
    )


async def get_current_user(
    user_id: Annotated[UUID, Depends(get_current_user_id)],
    user_repo: Annotated[UserRepositoryInterface[AsyncSession], Depends(user_repo_dependency)],
) -> User:
    user = await user_repo.get_by_id(user_id=user_id)
    if not user:
        raise UserNotFoundError()
    return user

async def subscription_repo_dependency(
    db_session: Annotated[AsyncSession, Depends(get_db_router)],
) -> SubscriptionRepositoryInterface:
    return await get_subscription_repository(db_session)


async def stripe_client_dependency() -> Any:
    secret = MySettings.STRIPE_SECRET_KEY
    if not secret:
        raise StripeNotConfiguredError(message="STRIPE_SECRET_KEY is not configured")
    stripe.api_key = secret or ""
    return stripe


def stripe_webhook_secret_dependency() -> str:
    secret = MySettings.STRIPE_WEBHOOK_SECRET
    if not secret:
        raise WebhookConfigError(message="STRIPE_WEBHOOK_SECRET is not configured")
    return secret


async def transaction_repo_dependency(
    db_session: Annotated[AsyncSession, Depends(get_db_router)],
) -> TransactionRepositoryInterface:
    return await get_transaction_repository(db_session)


async def referrer_repo_dependency(
    db_session: Annotated[AsyncSession, Depends(get_db_router)],
) -> ReferrerRepositoryInterface:
    return await get_referrer_repository(db_session)
