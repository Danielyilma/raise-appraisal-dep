from __future__ import annotations

from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, EmailStr

from app.core.domain.users.entities import User


class UserSignupSchema(BaseModel):
    name: str
    mobile: str
    email: EmailStr
    password: str
    agree_to_terms: bool
    tags: list[str] | None = None
    contact_other_detail: str | None = None


class UserLoginSchema(BaseModel):
    email: EmailStr
    password: str


class UserOutputSchema(BaseModel):
    id: UUID
    name: str
    mobile: str
    email: EmailStr
    tags: list[str]
    contact_other_detail: str | None = None
    created_at: datetime

    @staticmethod
    def from_entity(user: User) -> UserOutputSchema:
        return UserOutputSchema(
            id=user.id,
            name=user.name,
            mobile=user.mobile,
            email=user.email,
            tags=user.tags,
            contact_other_detail=user.contact_other_detail,
            created_at=user.created_at,
        )
    
class UserUpdateSchema(BaseModel):
    name: str | None = None
    mobile: str | None = None
    email: EmailStr | None = None
    tags: list[str] | None = None
    contact_other_detail: str | None = None


class UserAuthResponse(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    user: UserOutputSchema

