from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone
from enum import Enum
from typing import Literal
from uuid import UUID

from app.core.domain.commons.entities import BaseEntity

class BillingCycle(str, Enum):
    MONTHLY = "month"
    YEARLY = "year"

class PlanType(str, Enum):
    RECURRING = "recurring"
    ONE_TIME = "one_time"

@dataclass(kw_only=True)
class SubscriptionPlan(BaseEntity):
    name: str
    description: str | None = None
    price: float = 0.0
    token: int
    billing_cycle: BillingCycle | None = None
    currency: str = "usd"
    is_active: bool = True
    plan_type: PlanType
    stripe_product_id: str | None = None
    stripe_price_id: str | None = None


@dataclass(kw_only=True)
class Subscription(BaseEntity):
    external_id: str
    user_id: UUID
    plan_id: UUID
    status: Literal["ACTIVE", "PENDING"] = "PENDING"
    payment_status: Literal["UNPAID", "PAID"] = "UNPAID"
    current_token_usage: int = 0
    cancel_at_period_end: bool = False
