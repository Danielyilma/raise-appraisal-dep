from __future__ import annotations

from uuid import UUID

from pydantic import BaseModel, EmailStr


class UserInputSchema(BaseModel):
    phone_number: str
    username: str | None = None
    email: EmailStr | None = None
    password: str


class UserUpdateSchema(BaseModel):
    phone_number: str | None = None
    username: str | None = None
    email: EmailStr | None = None
    is_active: bool | None = None


class UserOutputSchema(BaseModel):
    id: UUID
    phone_number: str
    username: str | None = None
    email: EmailStr | None = None
    is_superuser: bool
    is_active: bool


class UserAuthResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserOutputSchema

