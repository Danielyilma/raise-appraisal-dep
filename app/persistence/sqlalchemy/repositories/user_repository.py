from __future__ import annotations

from uuid import UUID
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.domain.users.entities import User
from app.core.domain.users.protocols import UserRepositoryInterface


class UserRespositoryImp(UserRepositoryInterface[AsyncSession]):
    def __init__(self, *, db_session: AsyncSession):
        self.session = db_session
    
    async def get_by_id(self, user_id: UUID) -> User | None:
        stmt = select(User).where(User.id == user_id)
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()

    async def get_by_email(self, email: str) -> User | None:
        stmt = select(User).where(User.email == email)
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()

    async def create(self, user: User) -> User:
        self.session.add(user)
        await self.session.flush()
        return user


async def get_user_repository(
    db_session: AsyncSession,
) -> UserRepositoryInterface[AsyncSession]:
    return UserRespositoryImp(
        db_session=db_session,
    )

