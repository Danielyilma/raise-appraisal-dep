from __future__ import annotations

from datetime import datetime
from typing import Literal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field

from app.core.domain.subscription.entities import BillingCycle, PlanType


class SubscriptionPlanInputSchema(BaseModel):
    name: str = Field(..., min_length=1, max_length=200)
    description: str | None = Field(None, max_length=2000)
    price: float = Field(..., ge=0)
    token: int = Field(..., ge=0)
    billing_cycle: BillingCycle | None = Field(default=None)
    plan_type: PlanType = Field(default=None)
    currency: str = Field(default="usd", max_length=10)
    is_active: bool = True


class SubscriptionPlanUpdateSchema(BaseModel):
    name: str | None = None
    description: str | None = None
    price: float | None = None
    token: int | None = None
    billing_cycle: BillingCycle | None = None
    plan_type: PlanType | None = None
    currency: str | None = None
    is_active: bool | None = None


class SubscriptionPlanOutputSchema(BaseModel):
    model_config = ConfigDict(from_attributes=True, use_enum_values=True)

    id: UUID
    created_at: datetime
    updated_at: datetime
    name: str
    description: str | None
    price: float
    token: int
    billing_cycle: BillingCycle | None = None
    plan_type: PlanType
    currency: str
    is_active: bool
    stripe_product_id: str | None = None
    stripe_price_id: str | None = None


class SubscriptionInputSchema(BaseModel):
    external_id: str = Field(..., min_length=1, max_length=255)
    user_id: UUID
    plan_id: UUID
    status: Literal["ACTIVE", "PENDING"] = "PENDING"
    payment_status: Literal["UNPAID", "PAID"] = "UNPAID"
    current_token_usage: int = Field(default=0, ge=0)
    cancel_at_period_end: bool = False


class SubscriptionOutputSchema(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    created_at: datetime
    updated_at: datetime
    external_id: str
    user_id: UUID
    plan_id: UUID
    status: Literal["ACTIVE", "PENDING"]
    payment_status: Literal["UNPAID", "PAID"]
    current_token_usage: int
    cancel_at_period_end: bool
