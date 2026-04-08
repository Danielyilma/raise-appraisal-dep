from __future__ import annotations

from fastapi import APIRouter

api_v1_router = APIRouter(prefix="/api/v1")

from app.api.v1.routers.subscription_route import subscription_route
from app.api.v1.routers.transactions.routes import transactions_router, webhook_router, analytics_router
from app.api.v1.routers.user_router import user_router

api_v1_router.include_router(user_router)
api_v1_router.include_router(subscription_route)
api_v1_router.include_router(transactions_router)
api_v1_router.include_router(webhook_router)
api_v1_router.include_router(analytics_router)