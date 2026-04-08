from __future__ import annotations

from decimal import Decimal
from typing import Any
from uuid import UUID, uuid4

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.domain.subscription.entities import PlanType, Subscription
from app.core.domain.subscription.protocols import SubscriptionRepositoryInterface
from app.core.domain.transactions.entities import Transaction
from app.core.domain.transactions.protocols import TransactionRepositoryInterface
from app.core.services.transactions.exceptions import CheckoutError, StripeSessionError
from app.core.services.transactions.exceptions import (
    WebhookConfigError,
    WebhookProcessingError,
    WebhookSignatureError,
)
from app.config import MySettings


async def create_checkout_session(
    *,
    user_id: UUID,
    plan_id: UUID,
    subscription_repo: SubscriptionRepositoryInterface,
    transaction_repo: TransactionRepositoryInterface,
    db_session: AsyncSession,
    stripe_client: Any,
) -> dict[str, Any]:
    plan = await subscription_repo.get_plan_by_id(plan_id)
    if plan is None:
        raise CheckoutError(message="PLAN_NOT_FOUND", status_code=404)

    unit_amount = int(plan.price * 100)
    mode = "subscription" if plan.plan_type == PlanType.RECURRING else "payment"

    try:
        session = stripe_client.checkout.Session.create(
            mode=mode,
            line_items=[
                {
                    "price_data": {
                        "currency": plan.currency,
                        "product_data": {
                            "name": plan.name,
                            "description": plan.description or "",
                        },
                        "unit_amount": unit_amount,
                        **(
                            {"recurring": {"interval": plan.billing_cycle.value}}
                            if plan.plan_type == PlanType.RECURRING and plan.billing_cycle is not None
                            else {}
                        ),
                    },
                    "quantity": 1,
                }
            ],
            success_url=f"{MySettings.APP_URL}",
            cancel_url=f"{MySettings.APP_URL}",
            metadata={"user_id": str(user_id), "plan_id": str(plan_id)},
        )
    except Exception as exc:
        raise StripeSessionError() from exc

    subscription_external_id: str | None = None
    if plan.plan_type == PlanType.RECURRING:
        subscription_external_id = session.id
        pending_subscription = Subscription(
            external_id=subscription_external_id,
            user_id=user_id,
            plan_id=plan_id,
            status="PENDING",
            payment_status="UNPAID",
        )
        await subscription_repo.create_subscription(pending_subscription)

    subscription_id = pending_subscription.id if plan.plan_type == PlanType.RECURRING else None
    transaction = Transaction(
        user_id=user_id,
        subscription_id=subscription_id,
        description=f"Subscription for {plan.name} plan",
        amount=plan.price,
        currency=plan.currency.lower(),
        stripe_transaction_id=session.id,
        status="PENDING",
    )
    created = await transaction_repo.create(transaction)
    return {"checkout_url": session.url, "transaction_id": created.id}


async def handle_checkout_webhook(
    *,
    payload: bytes,
    signature: str | None,
    stripe_client: Any,
    webhook_secret: str | None,
    subscription_repo: SubscriptionRepositoryInterface,
    transaction_repo: TransactionRepositoryInterface,
    db_session: AsyncSession,
) -> dict[str, bool]:
    if not webhook_secret:
        raise WebhookConfigError()
    if not signature:
        raise WebhookSignatureError(message="MISSING_STRIPE_SIGNATURE")

    try:
        event = stripe_client.Webhook.construct_event(payload, signature, webhook_secret)
    except Exception as exc:
        raise WebhookSignatureError() from exc

    if event.type != "checkout.session.completed":
        return {"received": True}

    session_obj = event.data.object
    session_id = session_obj.id
    if not session_id:
        return {"received": True}

    try:
        await transaction_repo.update_by_stripe_transaction_id(
            stripe_transaction_id=session_id,
            status="COMPLETED",
        )
        subscription = await subscription_repo.get_by_external_id(session_id)
        if subscription is not None:
            subscription.status = "ACTIVE"
            subscription.payment_status = "PAID"
            await subscription_repo.update_subscription(subscription)
    except Exception as exc:
        raise WebhookProcessingError() from exc

    return {"received": True}