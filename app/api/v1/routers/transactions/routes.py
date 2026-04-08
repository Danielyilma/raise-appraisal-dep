from __future__ import annotations

from typing import Annotated, Any
from uuid import UUID

from app.core.domain.users.entities import User
from fastapi import APIRouter, Depends, Header, Request, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.dependency import (
    get_current_user,
    stripe_webhook_secret_dependency,
    stripe_client_dependency,
    subscription_repo_dependency,
    transaction_repo_dependency,
)
from app.api.subscriptions.schemas import (
    CheckoutRequest,
    CheckoutResponse,
    TransactionResponse,
    WebhookAckResponse,
)
from app.core.domain.subscription.protocols import SubscriptionRepositoryInterface
from app.core.domain.transactions.protocols import TransactionRepositoryInterface
from app.core.services.transactions.transaction_services import (
    create_checkout_session,
    handle_checkout_webhook,
)
from app.persistence.sqlalchemy.dependencies import get_db_router

transactions_router = APIRouter(prefix="/subscriptions", tags=["transactions"])
webhook_router = APIRouter(prefix="/webhooks", tags=["webhooks"])
analytics_router = APIRouter(prefix="/analytics", tags=["analytics"])


@transactions_router.post(
    "/checkout",
    response_model=CheckoutResponse,
    status_code=status.HTTP_200_OK,
)
async def checkout(
    payload: CheckoutRequest,
    user: Annotated[User, Depends(get_current_user)],
    db_session: Annotated[AsyncSession, Depends(get_db_router)],
    subscription_repo: Annotated[
        SubscriptionRepositoryInterface, Depends(subscription_repo_dependency)
    ],
    transaction_repo: Annotated[
        TransactionRepositoryInterface, Depends(transaction_repo_dependency)
    ],
    stripe_client: Annotated[Any, Depends(stripe_client_dependency)],
) -> CheckoutResponse:
    checkout_data = await create_checkout_session(
        user_id=user.id,
        plan_id=payload.plan_id,
        subscription_repo=subscription_repo,
        transaction_repo=transaction_repo,
        db_session=db_session,
        stripe_client=stripe_client,
    )
    return CheckoutResponse(**checkout_data)


@webhook_router.post(
    "/stripe",
    response_model=WebhookAckResponse,
    status_code=status.HTTP_200_OK,
)
async def stripe_webhook(
    request: Request,
    db_session: Annotated[AsyncSession, Depends(get_db_router)],
    subscription_repo: Annotated[
        SubscriptionRepositoryInterface, Depends(subscription_repo_dependency)
    ],
    transaction_repo: Annotated[
        TransactionRepositoryInterface, Depends(transaction_repo_dependency)
    ],
    stripe_client: Annotated[Any, Depends(stripe_client_dependency)],
    webhook_secret: Annotated[str, Depends(stripe_webhook_secret_dependency)],
    stripe_signature: Annotated[str | None, Header(alias="stripe-signature")] = None,
) -> WebhookAckResponse:
    payload = await request.body()
    result = await handle_checkout_webhook(
        payload=payload,
        signature=stripe_signature,
        stripe_client=stripe_client,
        webhook_secret=webhook_secret,
        subscription_repo=subscription_repo,
        transaction_repo=transaction_repo,
        db_session=db_session,
    )
    return WebhookAckResponse(**result)

@transactions_router.get(
    "/transaction/{transaction_id}",
    response_model=TransactionResponse,
    status_code=status.HTTP_200_OK,
)
async def get_transaction(
    transaction_id: UUID,
    user: Annotated[User, Depends(get_current_user)],
    transaction_repo: Annotated[TransactionRepositoryInterface, Depends(transaction_repo_dependency)],
) -> TransactionResponse:
    transaction = await transaction_repo.get_by_id(transaction_id)
    return TransactionResponse.from_entity(transaction)


@transactions_router.get(
    "/transactions",
    response_model=list[TransactionResponse],
    status_code=status.HTTP_200_OK,
)
async def get_transactions(
    user: Annotated[User, Depends(get_current_user)],
    transaction_repo: Annotated[TransactionRepositoryInterface, Depends(transaction_repo_dependency)],
) -> list[TransactionResponse]:
    transactions = await transaction_repo.get_transactions_by_user_id(user.id)
    return [TransactionResponse.from_entity(transaction) for transaction in transactions]

@analytics_router.get(
    "/document-anylysis",
    status_code=status.HTTP_200_OK,
)
async def get_document_analysis(
    user: Annotated[User, Depends(get_current_user)],
    transaction_repo: Annotated[TransactionRepositoryInterface, Depends(transaction_repo_dependency)],
) -> dict[str, Any]:
    return {"document_score": 0.85}