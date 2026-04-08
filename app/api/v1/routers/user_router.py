from __future__ import annotations

from typing import Annotated
from app.core.domain.users.entities import User
from pydantic import EmailStr
from fastapi import APIRouter, Depends
from fastapi.security import OAuth2PasswordRequestForm

from app.api.dependency import get_current_user, user_repo_dependency
from app.core.services.user_services.schemas import (
    UserAuthResponse,
    UserOutputSchema,
    UserSignupSchema,
    UserUpdateSchema,
)
from app.core.services.user_services.user_services import login_user, refresh_token_user, register_user, update_user_data
from app.core.domain.users.protocols import UserRepositoryInterface


user_router = APIRouter(prefix="/users", tags=["users"])


@user_router.post("/signup", response_model=UserAuthResponse)
async def signup(
    user_schema: UserSignupSchema,
    repo: Annotated[UserRepositoryInterface, Depends(user_repo_dependency)],
) -> UserAuthResponse:
    return await register_user(user_repo=repo, user_schema=user_schema)


@user_router.post("/login", response_model=UserAuthResponse)
async def login(
    login_schema: Annotated[OAuth2PasswordRequestForm, Depends()],
    repo: Annotated[UserRepositoryInterface, Depends(user_repo_dependency)],
) -> UserAuthResponse:
    return await login_user(user_repo=repo, email=login_schema.username, password=login_schema.password)


@user_router.post("/refresh-token", response_model=UserAuthResponse)
async def refresh_token(
    refresh_token: str,
    repo: Annotated[UserRepositoryInterface, Depends(user_repo_dependency)],
) -> UserAuthResponse:
    return await refresh_token_user(refresh_token=refresh_token, user_repo=repo)


@user_router.put("", response_model=UserOutputSchema)
async def update_user(
    user: Annotated[User, Depends(get_current_user)],
    repo: Annotated[UserRepositoryInterface, Depends(user_repo_dependency)],
    user_update_data: UserUpdateSchema,
) -> UserOutputSchema:
    return await update_user_data(data=user_update_data, user_repo=repo, user_id=user.id)


@user_router.get("/me", response_model=UserOutputSchema)
async def get_me(
    user: Annotated[User, Depends(get_current_user)],
) -> UserOutputSchema:
    return UserOutputSchema.from_entity(user)