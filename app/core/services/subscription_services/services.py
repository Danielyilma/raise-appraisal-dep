from __future__ import annotations

from typing import Any
from uuid import UUID

import stripe

from app.core.domain.subscription.entities import PlanType, Subscription, SubscriptionPlan
from app.core.domain.subscription.protocols import SubscriptionRepositoryInterface
from app.core.services.subscription_services.exceptions import (
    PlanNotFoundError,
    StripePlanSyncError,
    SubscriptionAlreadyExistsError,
    SubscriptionNotFoundError,
)
from app.core.services.subscription_services.schemas import (
    SubscriptionInputSchema,
    SubscriptionPlanInputSchema,
    SubscriptionPlanOutputSchema,
    SubscriptionOutputSchema,
    SubscriptionPlanUpdateSchema,
)


async def list_plans(
    *, subscription_repo: SubscriptionRepositoryInterface
) -> list[SubscriptionPlanOutputSchema]:
    plans = await subscription_repo.list_active_plans()
    return [SubscriptionPlanOutputSchema.model_validate(p) for p in plans]


async def create_plan(
    *,
    subscription_repo: SubscriptionRepositoryInterface,
    data: SubscriptionPlanInputSchema,
    stripe_client: Any,
) -> SubscriptionPlanOutputSchema:
    unit_amount = int(round(data.price * 100))

    try:
        product = stripe_client.Product.create(
            name=data.name,
            description=data.description or "",
        )

        price_args = {
            "product": product.id,
            "unit_amount": unit_amount,
            "currency": data.currency.lower(),
        }

        if data.plan_type == PlanType.RECURRING:
            price_args["recurring"] = {"interval": data.billing_cycle.value}

        price = stripe_client.Price.create(**price_args)
    except Exception as exc:  # type: ignore[reportAny]
        raise StripePlanSyncError(message="Failed to create subscription plan") from exc

    plan = SubscriptionPlan(
        name=data.name,
        description=data.description,
        price=data.price,
        token=data.token,
        billing_cycle=data.billing_cycle,
        plan_type=data.plan_type,
        currency=data.currency,
        is_active=data.is_active,
        stripe_product_id=product.id,
        stripe_price_id=price.id,
    )
    created = await subscription_repo.create_plan(plan)
    return SubscriptionPlanOutputSchema.model_validate(created)


async def get_plan(
    *, subscription_repo: SubscriptionRepositoryInterface, plan_id: UUID
) -> SubscriptionPlanOutputSchema:
    plan = await subscription_repo.get_plan_by_id(plan_id)
    if plan is None:
        raise PlanNotFoundError(message="Subscription plan not found")
    return SubscriptionPlanOutputSchema.model_validate(plan)


async def update_plan(
    *,
    subscription_repo: SubscriptionRepositoryInterface,
    plan_id: UUID,
    data: SubscriptionPlanUpdateSchema,
    stripe_client: Any,
) -> SubscriptionPlanOutputSchema:
    existing = await subscription_repo.get_plan_by_id(plan_id)
    if existing is None:
        raise PlanNotFoundError(message="Subscription plan not found")

    # 1. Update Stripe Product (Name/Description)
    if existing.stripe_product_id:
        stripe_client.Product.modify(
            existing.stripe_product_id,
            name=data.name,
            description=data.description,
        )

    # 2. Check if Price or Billing Cycle changed
    # Stripe Prices are immutable; if these change, we must create a NEW price
    price_changed = (
        existing.price != data.price or 
        existing.billing_cycle != data.billing_cycle or
        existing.plan_type != data.plan_type
    )
    
    if price_changed and existing.stripe_product_id:
        price_args = {
            "product": existing.stripe_product_id,
            "currency": data.currency.lower(),
            "unit_amount": int(data.price * 100),
        }

        if data.plan_type == PlanType.RECURRING:
            price_args["recurring"] = {"interval": data.billing_cycle.value}

        new_stripe_price = stripe_client.Price.create(**price_args)

        if existing.stripe_price_id:
            stripe_client.Price.modify(existing.stripe_price_id, active=False)

        existing.stripe_price_id = new_stripe_price.id

    # 3. Update Local Entity Fields
    update_data = data.model_dump(exclude_none=True)

    await subscription_repo.update_plan(plan_id=existing.id, update_data=update_data)
    plan = await subscription_repo.get_plan_by_id(plan_id)
    return SubscriptionPlanOutputSchema.model_validate(plan)


async def delete_plan(
    *, subscription_repo: SubscriptionRepositoryInterface, plan_id: UUID, stripe_client: Any
) -> None:
    existing = await subscription_repo.get_plan_by_id(plan_id)
    if existing is None:
        raise PlanNotFoundError(message="Subscription plan not found")
    
    try:
        if existing.stripe_product_id:
            stripe_client.Product.delete(existing.stripe_product_id)
        if existing.stripe_price_id:
            stripe_client.Price.delete(existing.stripe_price_id)
    
    except stripe.error.StripeError as e:
        stripe_client.Price.modify(existing.stripe_price_id, active=False)
        stripe_client.Product.modify(existing.stripe_product_id, active=False)

    await subscription_repo.delete_plan(plan_id)


async def create_subscription(
    *,
    subscription_repo: SubscriptionRepositoryInterface,
    data: SubscriptionInputSchema,
) -> SubscriptionOutputSchema:
    existing = await subscription_repo.get_by_user_id(data.user_id)
    if existing is not None:
        raise SubscriptionAlreadyExistsError(message="Subscription already exists")
    plan = await subscription_repo.get_plan_by_id(data.plan_id)
    if plan is None:
        raise PlanNotFoundError(message="Subscription plan not found")
    sub = Subscription(
        external_id=data.external_id,
        user_id=data.user_id,
        plan_id=data.plan_id,
        status=data.status,
        payment_status=data.payment_status,
        current_token_usage=data.current_token_usage,
        cancel_at_period_end=data.cancel_at_period_end,
    )
    created = await subscription_repo.create_subscription(sub)
    return SubscriptionOutputSchema.model_validate(created)


async def get_user_subscription(
    *, subscription_repo: SubscriptionRepositoryInterface, user_id: UUID
) -> SubscriptionOutputSchema:
    sub = await subscription_repo.get_by_user_id(user_id)
    if sub is None:
        raise SubscriptionNotFoundError(message="Subscription not found")
    return SubscriptionOutputSchema.model_validate(sub)


async def validate_user_subscription_service(
    *, subscription_repo: SubscriptionRepositoryInterface, user_id: UUID, plan_id: UUID
):
    sub = await subscription_repo.get_subscription_by_plan_id(subscription_plan_id=plan_id, user_id=user_id)
    if sub is None:
        return {"is_active": False, "reason": "user is not subscribed to this plan"}
    
    return {"is_active": True, "reason": None} 
