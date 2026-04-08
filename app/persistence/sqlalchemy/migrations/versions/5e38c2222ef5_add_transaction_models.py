"""add transaction models

Revision ID: 5e38c2222ef5
Revises: c6634f30ef6a
Create Date: 2026-04-08 02:11:44.732419

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision: str = '5e38c2222ef5'
down_revision: Union[str, None] = 'c6634f30ef6a'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table('referrers',
        sa.Column('user_id', sa.Uuid(), nullable=False),
        sa.Column('referral_code', sa.String(length=100), nullable=False),
        sa.Column('commission_rate', sa.Integer(), nullable=False),
        sa.Column('status', sa.String(length=64), nullable=False),
        sa.Column('total_payout', sa.Numeric(precision=10, scale=2), server_default='0', nullable=False),
        sa.ForeignKeyConstraint(['user_id'], ['users.id'], ondelete='RESTRICT'),
        sa.PrimaryKeyConstraint('user_id')
    )
    op.create_index(op.f('ix_referrers_referral_code'), 'referrers', ['referral_code'], unique=True)
    op.create_table('transactions',
        sa.Column('id', sa.Uuid(), nullable=False),
        sa.Column('user_id', sa.Uuid(), nullable=False),
        sa.Column('subscription_id', sa.Uuid(), nullable=True),
        sa.Column('amount', sa.Numeric(precision=10, scale=2), nullable=False),
        sa.Column('status', sa.String(length=64), nullable=False),
        sa.Column('description', sa.String(length=120), nullable=True),
        sa.Column('stripe_transaction_id', sa.String(length=120), nullable=True),
        sa.Column('currency', sa.String(length=120), nullable=False, server_default='usd'),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(['subscription_id'], ['subscriptions.id'], ondelete='SET NULL'),
        sa.ForeignKeyConstraint(['user_id'], ['users.id'], ondelete='RESTRICT'),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_transactions_subscription_id'), 'transactions', ['subscription_id'], unique=False)
    op.create_index(op.f('ix_transactions_user_id'), 'transactions', ['user_id'], unique=False)
    op.alter_column('subscription_plans', 'billing_cycle',
               existing_type=postgresql.ENUM('MONTHLY', 'YEARLY', name='billing_cycle'),
               nullable=True)


def downgrade() -> None:
    op.alter_column('subscription_plans', 'billing_cycle',
               existing_type=postgresql.ENUM('MONTHLY', 'YEARLY', name='billing_cycle'),
               nullable=False)
    op.drop_index(op.f('ix_transactions_user_id'), table_name='transactions')
    op.drop_index(op.f('ix_transactions_subscription_id'), table_name='transactions')
    op.drop_table('transactions')
    op.drop_index(op.f('ix_referrers_referral_code'), table_name='referrers')
    op.drop_table('referrers')
