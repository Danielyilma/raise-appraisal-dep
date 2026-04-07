from __future__ import annotations

from typing import Annotated

from fastapi import APIRouter, Depends

from app.api.dependency import user_repo_dependency
from app.core.services.user_services.schemas import (
    UserAuthResponse,
    UserLoginSchema,
    UserSignupSchema,
)
from app.core.services.user_services.user_services import login_user, register_user
from app.domain.user.protocols import UserRepositoryInterface


user_router = APIRouter(prefix="/users", tags=["users"])


@user_router.post("/signup", response_model=UserAuthResponse)
async def signup(
    user_schema: UserSignupSchema,
    repo: Annotated[UserRepositoryInterface, Depends(user_repo_dependency)],
) -> UserAuthResponse:
    return await register_user(user_repo=repo, user_schema=user_schema)


@user_router.post("/login", response_model=UserAuthResponse)
async def login(
    login_schema: UserLoginSchema,
    repo: Annotated[UserRepositoryInterface, Depends(user_repo_dependency)],
) -> UserAuthResponse:
    return await login_user(user_repo=repo, login_schema=login_schema)