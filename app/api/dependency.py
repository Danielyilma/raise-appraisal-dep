from __future__ import annotations

from typing import Annotated

from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.domain.user.protocols import UserRepositoryInterface
from app.persistence.sqlalchemy.dependencies import get_db_router
from app.persistence.sqlalchemy.repositories.user_repository import get_user_repository


async def user_repo_dependency(
    db_session: Annotated[AsyncSession, Depends(get_db_router)],
) -> UserRepositoryInterface[AsyncSession]:
    return await get_user_repository(db_session)

