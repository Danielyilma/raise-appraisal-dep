from __future__ import annotations

from dataclasses import dataclass, field

from app.core.domain.commons.entities import BaseEntity


@dataclass(kw_only=True)
class User(BaseEntity):
    name: str
    mobile: str
    email: str
    password_hash: str
    password_salt: str | None = None
    agree_to_terms: bool = False
    tags: list[str] = field(default_factory=list)
    contact_other_detail: str | None = None