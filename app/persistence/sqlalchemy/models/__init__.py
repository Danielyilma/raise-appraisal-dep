from __future__ import annotations

from sqlalchemy.orm import registry

from app.persistence.sqlalchemy.models.subscription_model import map_subscription_tables
from app.persistence.sqlalchemy.models.transaction_model import (
    map_transaction_table,
)
from app.persistence.sqlalchemy.models.user_model import map_user_table


def map_models(mapper_registry: registry) -> registry:
    map_user_table(mapper_registry)
    map_subscription_tables(mapper_registry)
    map_transaction_table(mapper_registry)

    return mapper_registry
