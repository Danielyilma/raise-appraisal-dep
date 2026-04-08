from __future__ import annotations

import sqlalchemy as sa
from sqlalchemy import ForeignKey, Table
from sqlalchemy.orm import registry

from app.core.domain.transactions.entities import Referrer, Transaction
from app.persistence.sqlalchemy.map_registry import MapperRegistry

transaction_table = Table(
    "transactions",
    MapperRegistry.metadata,
    sa.Column("id", sa.Uuid, primary_key=True),
    sa.Column("user_id", sa.Uuid, ForeignKey("users.id", ondelete="RESTRICT"), nullable=False, index=True),
    sa.Column(
        "subscription_id",
        sa.Uuid,
        ForeignKey("subscriptions.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    ),
    sa.Column("amount", sa.Numeric(10, 2), nullable=False),
    sa.Column("status", sa.String(length=64), nullable=False),
    sa.Column("description", sa.String(length=120), nullable=True),
    sa.Column("stripe_transaction_id", sa.String(length=120), nullable=True),
    sa.Column("currency", sa.String(length=120), nullable=False),
    sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
    sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
)

referrer_table = Table(
    "referrers",
    MapperRegistry.metadata,
    sa.Column("user_id", sa.Uuid, ForeignKey("users.id", ondelete="RESTRICT"), primary_key=True),
    sa.Column("referral_code", sa.String(length=100), nullable=False, unique=True, index=True),
    sa.Column("commission_rate", sa.Integer, nullable=False),
    sa.Column("status", sa.String(length=64), nullable=False),
    sa.Column("total_payout", sa.Numeric(10, 2), nullable=False, server_default="0"),
)


def map_transaction_table(mapper_registry: registry) -> None:
    mapper_registry.map_imperatively(Transaction, transaction_table)
    mapper_registry.map_imperatively(Referrer, referrer_table)
