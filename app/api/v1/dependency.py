from __future__ import annotations

from collections.abc import AsyncIterator

from sqlalchemy.ext.asyncio import AsyncSession

from app.persistence.sqlalchemy.dependencies import get_db_router


