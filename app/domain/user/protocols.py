from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Generic, TypeVar

from app.core.domain.users.entities import User

TSession = TypeVar("TSession")


class UserRepositoryInterface(ABC, Generic[TSession]):
    @abstractmethod
    async def get_by_email(self, email: str) -> User | None: ...

    @abstractmethod
    async def create(self, user: User) -> User: ...

