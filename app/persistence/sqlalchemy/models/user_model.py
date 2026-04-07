from __future__ import annotations

import sqlalchemy as sa
from sqlalchemy import Table
from sqlalchemy.orm import registry

from app.core.domain.users.entities import User
from app.persistence.sqlalchemy.map_registry import MapperRegistry
from app.persistence.sqlalchemy.repositories.serializers import PydanticSerializer

user_table = Table(
    "users",
    MapperRegistry.metadata,
    sa.Column("id", sa.Uuid, primary_key=True),
    sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
    sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
    sa.Column("name", sa.String(length=200), nullable=False),
    sa.Column("mobile", sa.String(length=32), nullable=False),
    sa.Column("email", sa.String(length=320), nullable=False, unique=True, index=True),
    sa.Column("password_hash", sa.String(length=500), nullable=False),
    sa.Column("password_salt", sa.String(length=500), nullable=True),
    sa.Column("agree_to_terms", sa.Boolean(), nullable=False),
    sa.Column("tags", PydanticSerializer(list[str]), nullable=False),
    sa.Column("contact_other_detail", sa.String(length=500), nullable=True)
)


def map_user_table(mapper_registry: registry) -> None:
    mapper_registry.map_imperatively(User, user_table)
