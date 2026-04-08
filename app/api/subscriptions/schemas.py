from __future__ import annotations

from datetime import datetime
from decimal import Decimal
from uuid import UUID

from app.core.domain.transactions.entities import Transaction
from pydantic import BaseModel, ConfigDict


class CheckoutRequest(BaseModel):
    plan_id: UUID


class TransactionResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    user_id: UUID
    subscription_id: str | None
    amount: Decimal
    status: str
    created_at: datetime


class ReferrerResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    user_id: UUID
    referral_code: str
    commission_rate: int
    status: str
    total_payout: Decimal


class CheckoutResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    checkout_url: str
    transaction_id: UUID


class WebhookAckResponse(BaseModel):
    received: bool



class DocumentAnalysisResponse(BaseModel):
    document_score: float

class TransactionResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    user_id: UUID
    subscription_id: UUID | None
    amount: Decimal
    status: str
    created_at: datetime

    @classmethod
    def from_entity(cls, transaction: Transaction) -> "TransactionResponse":
        return cls(
            id=transaction.id,
            user_id=transaction.user_id,
            subscription_id=transaction.subscription_id,
            amount=transaction.amount,
            status=transaction.status,
            created_at=transaction.created_at,
        )