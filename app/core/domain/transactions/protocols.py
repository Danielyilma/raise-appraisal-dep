from __future__ import annotations

from typing import Protocol, abstractmethod
from uuid import UUID

from app.core.domain.transactions.entities import Referrer, Transaction


class TransactionRepositoryInterface(Protocol):

    @abstractmethod
    async def create(self, transaction: Transaction) -> Transaction: ...

    @abstractmethod
    async def get_by_id(self, transaction_id: str) -> Transaction | None: ...

    @abstractmethod
    async def get_transactions_by_user_id(self, user_id: UUID) -> list[Transaction]: ...

    @abstractmethod
    async def update_transaction(self, transaction_id: str, status: str) -> Transaction | None: ...

    @abstractmethod
    async def update_by_stripe_transaction_id(
        self,
        stripe_transaction_id: str,
        status: str,
    ) -> Transaction | None: ...


class ReferrerRepositoryInterface(Protocol):
    @abstractmethod
    async def create(self, referrer: Referrer) -> Referrer: ...

    @abstractmethod
    async def get_by_id(self, user_id: UUID) -> Referrer | None: ...

