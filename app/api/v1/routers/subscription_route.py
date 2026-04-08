from __future__ import annotations

from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, status

from app.api.dependency import get_current_user, stripe_client_dependency, subscription_repo_dependency
from app.core.domain.subscription.protocols import SubscriptionRepositoryInterface
from app.core.domain.users.entities import User
from app.core.services.subscription_services.schemas import (
    SubscriptionOutputSchema,
    SubscriptionPlanInputSchema,
    SubscriptionPlanOutputSchema,
    SubscriptionPlanUpdateSchema,
)
from app.core.services.subscription_services.services import (
    create_plan,
    delete_plan,
    get_plan,
    get_user_subscription,
    list_plans,
    update_plan,
    validate_user_subscription_service,
)

subscription_route = APIRouter(tags=["subscription"])


@subscription_route.get(
    "/subscription-plans",
    response_model=list[SubscriptionPlanOutputSchema],
)
async def list_subscription_plans(
    repo: Annotated[
        SubscriptionRepositoryInterface, Depends(subscription_repo_dependency)
    ],
) -> list[SubscriptionPlanOutputSchema]:
    return await list_plans(subscription_repo=repo)


@subscription_route.post(
    "/subscription-plan",
    response_model=SubscriptionPlanOutputSchema,
    status_code=status.HTTP_201_CREATED,
)
async def create_subscription_plan(
    data: SubscriptionPlanInputSchema,
    repo: Annotated[
        SubscriptionRepositoryInterface, Depends(subscription_repo_dependency)
    ],
    stripe_client: Annotated[object, Depends(stripe_client_dependency)],
) -> SubscriptionPlanOutputSchema:
    return await create_plan(subscription_repo=repo, data=data, stripe_client=stripe_client)


@subscription_route.get(
    "/subscription-plan/{plan_id}",
    response_model=SubscriptionPlanOutputSchema,
)
async def get_subscription_plan(
    plan_id: UUID,
    repo: Annotated[
        SubscriptionRepositoryInterface, Depends(subscription_repo_dependency)
    ],
) -> SubscriptionPlanOutputSchema:
    return await get_plan(subscription_repo=repo, plan_id=plan_id)


@subscription_route.put(
    "/subscription-plan/{plan_id}",
    response_model=SubscriptionPlanOutputSchema,
)
async def update_subscription_plan(
    plan_id: UUID,
    data: SubscriptionPlanUpdateSchema,
    repo: Annotated[
        SubscriptionRepositoryInterface, Depends(subscription_repo_dependency)
    ],
    stripe_client: Annotated[object, Depends(stripe_client_dependency)],
) -> SubscriptionPlanOutputSchema:
    return await update_plan(subscription_repo=repo, plan_id=plan_id, data=data, stripe_client=stripe_client)


@subscription_route.delete(
    "/subscription-plan/{plan_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
async def delete_subscription_plan(
    plan_id: UUID,
    repo: Annotated[
        SubscriptionRepositoryInterface, Depends(subscription_repo_dependency)
    ],
    stripe_client: Annotated[object, Depends(stripe_client_dependency)],
) -> None:
    await delete_plan(subscription_repo=repo, plan_id=plan_id, stripe_client=stripe_client)


@subscription_route.get(
    "/subscription/current",
    response_model=SubscriptionOutputSchema,
)
async def get_current_user_subscription(
    user: Annotated[User, Depends(get_current_user)],
    repo: Annotated[
        SubscriptionRepositoryInterface, Depends(subscription_repo_dependency)
    ]
) -> SubscriptionOutputSchema:
    return await get_user_subscription(subscription_repo=repo, user_id=user.id)


@subscription_route.get(
    "/subscription/{plan_id}/check",
)
async def validate_user_subscription(
    plan_id: UUID,
    user: Annotated[User, Depends(get_current_user)],
    repo: Annotated[
        SubscriptionRepositoryInterface, Depends(subscription_repo_dependency)
    ]
):
    return await validate_user_subscription_service(
        subscription_repo=repo,
        plan_id=plan_id,
        user_id=user.id
    )