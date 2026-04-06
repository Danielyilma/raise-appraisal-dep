from __future__ import annotations

from fastapi import APIRouter

from app.api.v1.routers.user_router import users_router

api_v1_router = APIRouter(prefix="/api/v1")
