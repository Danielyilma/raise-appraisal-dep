from __future__ import annotations

from typing import Annotated, Any

import os
from app.config import MySettings
from app.core.domain.subscription.protocols import SubscriptionRepositoryInterface
from app.core.services.subscription_services.exceptions import StripeNotConfiguredError
import stripe
from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.domain.user.protocols import UserRepositoryInterface
from app.persistence.sqlalchemy.dependencies import get_db_router
from app.persistence.sqlalchemy.repositories.user_repository import get_user_repository
from app.persistence.sqlalchemy.repositories.subscription_repository import (
    get_subscription_repository,
)


async def user_repo_dependency(
    db_session: Annotated[AsyncSession, Depends(get_db_router)],
) -> UserRepositoryInterface[AsyncSession]:
    return await get_user_repository(db_session)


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

