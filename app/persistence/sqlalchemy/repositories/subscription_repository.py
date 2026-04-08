from __future__ import annotations

from uuid import UUID
import uuid

from sqlalchemy import delete, select, update
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.domain.subscription.entities import Subscription, SubscriptionPlan
from app.core.domain.subscription.protocols import SubscriptionRepositoryInterface
from app.core.services.subscription_services.exceptions import PlanNotFoundError
from app.persistence.sqlalchemy.models.subscription_model import subscription_plans_table


class SubscriptionRepository(SubscriptionRepositoryInterface):
    def __init__(self, *, db_session: AsyncSession) -> None:
        self.session = db_session

    async def get_subscription_by_id(self, subscription_id: UUID) -> Subscription | None:
        stmt = select(Subscription).where(Subscription.id == subscription_id)
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()
    
    async def get_subscription_by_plan_id(self, subscription_plan_id: UUID, user_id: UUID) -> Subscription | None:
        stmt = select(Subscription).where(Subscription.plan_id == subscription_plan_id, Subscription.user_id == user_id)
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()

    async def get_by_user_id(self, user_id: UUID) -> Subscription | None:
        stmt = select(Subscription).where(Subscription.user_id == user_id)
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()

    async def get_by_external_id(self, external_id: str) -> Subscription | None:
        stmt = select(Subscription).where(Subscription.external_id == external_id)
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()

    async def create_subscription(self, subscription: Subscription) -> Subscription:
        self.session.add(subscription)
        await self.session.flush()
        return subscription

    async def update_subscription(self, subscription: Subscription) -> Subscription:
        existing = await self.get_subscription_by_id(subscription.id)
        if existing is None:
            self.session.add(subscription)
            await self.session.flush()
            return subscription
        existing.external_id = subscription.external_id
        existing.user_id = subscription.user_id
        existing.plan_id = subscription.plan_id
        existing.status = subscription.status
        existing.payment_status = subscription.payment_status
        existing.current_token_usage = subscription.current_token_usage
        existing.cancel_at_period_end = subscription.cancel_at_period_end
        existing.updated_at = subscription.updated_at
        await self.session.flush()
        return existing

    async def get_plan_by_id(self, plan_id: UUID) -> SubscriptionPlan | None:
        stmt = select(SubscriptionPlan).where(SubscriptionPlan.id == plan_id)
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()

    async def create_plan(self, plan: SubscriptionPlan) -> SubscriptionPlan:
        self.session.add(plan)
        await self.session.flush()
        return plan

    async def update_plan(self, *, plan_id: uuid.UUID, update_data: dict) -> SubscriptionPlan:
        stmt = (
            update(subscription_plans_table)
            .where(subscription_plans_table.c.id == plan_id)
            .values(**update_data)
            .returning(SubscriptionPlan)
        )

        result = await self.session.execute(stmt)
        await self.session.commit()
        updated_plan = result.scalar_one()

        if updated_plan is None:
            raise PlanNotFoundError(message="Plan not found during update")

        return updated_plan

    async def delete_plan(self, plan_id: UUID) -> None:
        stmt = delete(SubscriptionPlan).where(SubscriptionPlan.id == plan_id)
        await self.session.execute(stmt)

    async def list_active_plans(self) -> list[SubscriptionPlan]:
        stmt = (
            select(SubscriptionPlan)
            .where(SubscriptionPlan.is_active.is_(True))
            .order_by(SubscriptionPlan.name)
        )
        result = await self.session.execute(stmt)
        return list(result.scalars().all())


async def get_subscription_repository(
    db_session: AsyncSession,
) -> SubscriptionRepositoryInterface:
    return SubscriptionRepository(db_session=db_session)
