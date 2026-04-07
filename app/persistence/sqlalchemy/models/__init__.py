from __future__ import annotations

from sqlalchemy.orm import registry
from app.persistence.sqlalchemy.models.user_model import map_user_table

def map_models(mapper_registry: registry) -> None:
    map_user_table(mapper_registry)

    return mapper_registry
