from __future__ import annotations
from uuid import UUID

import jwt
from pydantic import EmailStr
from app.core.domain.users.entities import User
from app.core.domain.users.exceptions import UserNotFoundError
from app.core.security.jwt import decode_token, generate_new_token
from app.core.security.password import hash_password, verify_password
from app.core.domain.users.protocols import UserRepositoryInterface
from app.core.services.user_services.exceptions import (
    EmailExistsError,
    InvalidCredentialsError,
)
from app.core.services.user_services.schemas import (
    UserAuthResponse,
    UserOutputSchema,
    UserSignupSchema,
    UserUpdateSchema,
)


async def register_user(
    *,
    user_repo: UserRepositoryInterface,
    user_schema: UserSignupSchema,
) -> UserAuthResponse:
    email = user_schema.email.lower()
    existing = await user_repo.get_by_email(email)
    if existing is not None:
        raise EmailExistsError()

    user = User(
        name=user_schema.name,
        mobile=user_schema.mobile,
        email=email,
        password_hash=hash_password(user_schema.password),
        password_salt=None,
        agree_to_terms=user_schema.agree_to_terms,
        tags=user_schema.tags,
        contact_other_detail=user_schema.contact_other_detail,
    )
    user = await user_repo.create(user)

    access_token = generate_new_token(
        data={"sub": str(user.id)}
    )
    refresh_token = generate_new_token(
        data={"sub": str(user.id)}
    )
    return UserAuthResponse(access_token=access_token, refresh_token=refresh_token, user=UserOutputSchema.from_entity(user))


async def login_user(
    *,
    user_repo: UserRepositoryInterface,
    email: EmailStr,
    password: str,
) -> UserAuthResponse:
    user = await user_repo.get_by_email(email)
    if user is None or not verify_password(password, user.password_hash):
        raise InvalidCredentialsError()

    access_token = generate_new_token(
        data={"sub": str(user.id)}
    )
    refresh_token = generate_new_token(
        data={"sub": str(user.id)}
    )
    return UserAuthResponse(access_token=access_token, refresh_token=refresh_token, user=UserOutputSchema.from_entity(user))


async def refresh_token_user(
    *,
    refresh_token: str,
    user_repo: UserRepositoryInterface,
) -> UserAuthResponse:
    payload = decode_token(refresh_token)

    if "sub" not in payload:
        raise jwt.InvalidTokenError("Token payload missing 'sub' claim")
    
    user_id = UUID(str(payload["sub"]))

    user = await user_repo.get_by_id(user_id=user_id)

    if not user:
        raise UserNotFoundError()

    access_token = generate_new_token(
        data={"sub": str(user.id)}
    )
    refresh_token = generate_new_token(
        data={"sub": str(user.id)}
    )
    return UserAuthResponse(access_token=access_token, refresh_token=refresh_token, user=UserOutputSchema.from_entity(user))


async def update_user_data(data: UserUpdateSchema, user_repo: UserRepositoryInterface, user_id: UUID) -> UserOutputSchema:    
    update_data = data.model_dump(exclude_none=True)
    user = await user_repo.update_user(user_id=user_id, update_data=update_data)
    return UserOutputSchema.from_entity(user)
