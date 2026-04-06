# FastAPI Async Blueprint Scaffold

Reusable project setup with:
- FastAPI app factory
- Async SQLAlchemy session management (commit/rollback centralized)
- Alembic async migrations
- JWT + password utilities

Users/Auth endpoints are **present but not implemented yet** (return `501`).

## Local run

```bash
uv sync
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

## Migrations

```bash
alembic -c app/persistence/sqlalchemy/alembic.ini upgrade head
```

## Tests

```bash
uv run pytest
```

## Docker (optional)

```bash
docker compose up --build
```

