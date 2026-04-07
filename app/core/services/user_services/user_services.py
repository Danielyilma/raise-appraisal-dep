from __future__ import annotations

from app.core.domain.users.entities import User
from app.core.security.jwt import generate_new_token
from app.core.security.password import hash_password, verify_password
from app.domain.user.protocols import UserRepositoryInterface
from app.core.services.user_services.exceptions import (
    EmailExistsError,
    InvalidCredentialsError,
)
from app.core.services.user_services.schemas import (
    UserAuthResponse,
    UserLoginSchema,
    UserOutputSchema,
    UserSignupSchema,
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
    login_schema: UserLoginSchema,
) -> UserAuthResponse:
    email = login_schema.email.lower()
    user = await user_repo.get_by_email(email)
    if user is None or not verify_password(login_schema.password, user.password_hash):
        raise InvalidCredentialsError()

    access_token = generate_new_token(
        data={"sub": str(user.id)}
    )
    refresh_token = generate_new_token(
        data={"sub": str(user.id)}
    )
    return UserAuthResponse(access_token=access_token, refresh_token=refresh_token, user=UserOutputSchema.from_entity(user))
