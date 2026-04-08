from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone
from locale import currency
from typing import Literal
from app.core.domain.commons.entities import BaseEntity
from uuid import UUID


@dataclass(kw_only=True)
class Transaction(BaseEntity):
    user_id: UUID
    subscription_id: UUID | None = None
    description: str | None = None
    amount: float
    stripe_transaction_id: str | None = None
    currency: str = "usd"
    status: Literal["PENDING", "COMPLETED", "FAILED"]


@dataclass(kw_only=True)
class Referrer(BaseEntity):
    user_id: UUID
    referral_code: str
    commission_rate: int
    status: str
    total_payout: float

