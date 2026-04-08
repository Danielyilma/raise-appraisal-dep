from __future__ import annotations

from uuid import UUID

from sqlalchemy import select, update
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.domain.transactions.entities import Referrer, Transaction
from app.core.domain.transactions.protocols import (
    ReferrerRepositoryInterface,
    TransactionRepositoryInterface,
)
from app.persistence.sqlalchemy.models.transaction_model import referrer_table, transaction_table


class TransactionRepositoryImp(TransactionRepositoryInterface):
    def __init__(self, *, db_session: AsyncSession) -> None:
        self.session = db_session

    async def create(self, transaction: Transaction) -> Transaction:
        self.session.add(transaction)
        await self.session.flush()
        return transaction

    async def get_by_id(self, transaction_id: str) -> Transaction | None:
        stmt = select(Transaction).where(Transaction.id == transaction_id)
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()
    
    async def get_transactions_by_user_id(self, user_id: UUID) -> list[Transaction]:
        stmt = select(Transaction).where(Transaction.user_id == user_id)
        result = await self.session.execute(stmt)
        return result.scalars().all()

    async def update_transaction(self, transaction_id: str, status: str) -> Transaction | None:
        stmt = (
            update(transaction_table)
            .where(transaction_table.c.id == transaction_id)
            .values(status=status)
            .returning(
                transaction_table.c.id,
                transaction_table.c.user_id,
                transaction_table.c.subscription_id,
                transaction_table.c.amount,
                transaction_table.c.status,
                transaction_table.c.created_at,
            )
        )
        result = await self.session.execute(stmt)
        row = result.one_or_none()
        if row is None:
            return None
        return Transaction(**row._mapping)

    async def update_by_stripe_transaction_id(
        self,
        stripe_transaction_id: str,
        status: str,
    ) -> Transaction | None:
        stmt = (
            update(transaction_table)
            .where(transaction_table.c.stripe_transaction_id == stripe_transaction_id)
            .values(status=status)
            .returning(
                transaction_table.c.id,
                transaction_table.c.user_id,
                transaction_table.c.subscription_id,
                transaction_table.c.amount,
                transaction_table.c.status,
                transaction_table.c.description,
                transaction_table.c.stripe_transaction_id,
                transaction_table.c.currency,
                transaction_table.c.created_at,
                transaction_table.c.updated_at,
            )
        )
        result = await self.session.execute(stmt)
        row = result.one_or_none()
        if row is None:
            return None
        return Transaction(**row._mapping)


class ReferrerRepositoryImp(ReferrerRepositoryInterface):
    def __init__(self, *, db_session: AsyncSession) -> None:
        self.session = db_session

    async def create(self, referrer: Referrer) -> Referrer:
        self.session.add(referrer)
        await self.session.flush()
        return referrer

    async def get_by_id(self, user_id: UUID) -> Referrer | None:
        stmt = select(Referrer).where(Referrer.user_id == user_id)
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()


async def get_transaction_repository(
    db_session: AsyncSession,
) -> TransactionRepositoryInterface:
    return TransactionRepositoryImp(db_session=db_session)


async def get_referrer_repository(
    db_session: AsyncSession,
) -> ReferrerRepositoryInterface:
    return ReferrerRepositoryImp(db_session=db_session)

