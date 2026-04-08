from __future__ import annotations

from abc import abstractmethod
from typing import TYPE_CHECKING, Protocol
from uuid import UUID

if TYPE_CHECKING:
    from app.core.domain.subscription.entities import Subscription, SubscriptionPlan


class SubscriptionRepositoryInterface(Protocol):

    @abstractmethod
    async def get_subscription_by_id(self, subscription_id: UUID) -> Subscription | None: ...

    @abstractmethod
    async def get_subscription_by_plan_id(self, subscription_plan_id: UUID, user_id: UUID) -> Subscription | None: ...

    @abstractmethod
    async def get_by_user_id(self, user_id: UUID) -> Subscription | None: ...

    @abstractmethod
    async def get_by_external_id(self, external_id: str) -> Subscription | None: ...

    @abstractmethod
    async def create_subscription(self, subscription: Subscription) -> Subscription: ...

    @abstractmethod
    async def update_subscription(self, subscription: Subscription) -> Subscription: ...

    @abstractmethod
    async def get_plan_by_id(self, plan_id: UUID) -> SubscriptionPlan | None: ...

    @abstractmethod
    async def create_plan(self, plan: SubscriptionPlan) -> SubscriptionPlan: ...

    @abstractmethod
    async def update_plan(self, *, plan_id: UUID, update_data: dict) -> SubscriptionPlan: ...

    @abstractmethod
    async def delete_plan(self, plan_id: UUID) -> None: ...

    @abstractmethod
    async def list_active_plans(self) -> list[SubscriptionPlan]: ...
