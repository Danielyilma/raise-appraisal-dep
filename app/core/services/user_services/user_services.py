from __future__ import annotations

from uuid import UUID

from app.core.domain.user.protocols import UserRepositoryInterface
from app.core.services.user_services.schemas import UserInputSchema, UserUpdateSchema


async def register_user(*, repo: UserRepositoryInterface, user_in: UserInputSchema):
    _ = (repo, user_in)
    raise NotImplementedError


async def login_user(*, repo: UserRepositoryInterface, username: str, password: str):
    _ = (repo, username, password)
    raise NotImplementedError


async def update_user(*, repo: UserRepositoryInterface, user_id: UUID, user_in: UserUpdateSchema):
    _ = (repo, user_id, user_in)
    raise NotImplementedError


async def delete_user(*, repo: UserRepositoryInterface, user_id: UUID) -> None:
    _ = (repo, user_id)
    raise NotImplementedError

