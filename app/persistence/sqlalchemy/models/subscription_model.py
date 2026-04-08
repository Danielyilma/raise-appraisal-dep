from __future__ import annotations

import sqlalchemy as sa
from sqlalchemy import ForeignKey, Table
from sqlalchemy.orm import registry

from app.core.domain.subscription.entities import BillingCycle, PlanType, Subscription, SubscriptionPlan
from app.persistence.sqlalchemy.map_registry import MapperRegistry

subscription_plans_table = Table(
    "subscription_plans",
    MapperRegistry.metadata,
    sa.Column("id", sa.Uuid, primary_key=True),
    sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
    sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
    sa.Column("name", sa.String(length=200), nullable=False),
    sa.Column("description", sa.String(length=2000), nullable=True),
    sa.Column("price", sa.Float, nullable=False, server_default="0"),
    sa.Column("token", sa.Integer, nullable=False, server_default="0"),
    sa.Column(
        "billing_cycle",
        sa.Enum(BillingCycle, name="billing_cycle"),
        nullable=True,
    ),
    sa.Column(
        "plan_type",
        sa.Enum(PlanType, name="plan_type"),
        nullable=False,
    ),
    sa.Column("currency", sa.String(length=10), nullable=False, server_default="usd"),
    sa.Column("is_active", sa.Boolean(), nullable=False, server_default=sa.true()),
    sa.Column("stripe_product_id", sa.String(length=255), nullable=True, index=True),
    sa.Column("stripe_price_id", sa.String(length=255), nullable=True, index=True),
)

subscriptions_table = Table(
    "subscriptions",
    MapperRegistry.metadata,
    sa.Column("id", sa.Uuid, primary_key=True),
    sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
    sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
    sa.Column("external_id", sa.String(length=255), nullable=False, unique=True, index=True),
    sa.Column("user_id", sa.Uuid, ForeignKey("users.id", ondelete="RESTRICT"), nullable=False, index=True),
    sa.Column(
        "plan_id",
        sa.Uuid,
        ForeignKey("subscription_plans.id", ondelete="SET NULL"),
        nullable=False,
        index=True,
    ),
    sa.Column("status", sa.String(length=16), nullable=False, server_default="PENDING"),
    sa.Column("payment_status", sa.String(length=16), nullable=False, server_default="UNPAID"),
    sa.Column("current_token_usage", sa.Integer, nullable=False, server_default="0"),
    sa.Column("cancel_at_period_end", sa.Boolean(), nullable=False, server_default=sa.false()),
)

def map_subscription_tables(mapper_registry: registry) -> None:
    mapper_registry.map_imperatively(SubscriptionPlan, subscription_plans_table)
    mapper_registry.map_imperatively(Subscription, subscriptions_table)
