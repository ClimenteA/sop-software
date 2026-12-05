import uuid
from datetime import UTC, datetime
from enum import StrEnum
from typing import Any

from pydantic import BaseModel, field_validator
from pydantic import Field as PydanticField
from sqlalchemy import JSON, Column, UniqueConstraint
from sqlmodel import Field, Relationship, SQLModel


def utcnow() -> datetime:
    return datetime.now(UTC)


class Role(StrEnum):
    READER = "reader"
    SME = "sme"
    ADMIN = "admin"


# ---------------------------------------------------------------------------
# Database tables
# ---------------------------------------------------------------------------


class SopWriter(SQLModel, table=True):
    __tablename__ = "sop_writers"

    sop_id: int = Field(foreign_key="sops.id", primary_key=True, ondelete="CASCADE")
    user_id: str = Field(
        foreign_key="users.user_id", primary_key=True, ondelete="CASCADE"
    )


class User(SQLModel, table=True):
    __tablename__ = "users"

    id: int | None = Field(default=None, primary_key=True)
    user_id: str = Field(
        default_factory=lambda: str(uuid.uuid4()),
        unique=True,
        index=True,
        max_length=36,
    )
    tenant_id: str = Field(index=True, max_length=36)
    name: str = Field(max_length=100)
    company: str = Field(index=True, max_length=100)
    email: str = Field(unique=True, index=True, max_length=255)
    password_hash: str = Field(max_length=255)
    role: str = Field(default=Role.READER.value, max_length=10)
    avatar: str | None = None
    created_on: datetime = Field(default_factory=utcnow)
    updated_on: datetime = Field(default_factory=utcnow)

    sops: list["Sop"] = Relationship(back_populates="writers", link_model=SopWriter)


class Sop(SQLModel, table=True):
    __tablename__ = "sops"

    id: int | None = Field(default=None, primary_key=True)
    sop_id: str = Field(unique=True, index=True, max_length=255)
    title: str = Field(index=True, max_length=255)
    purpose: str
    application: str
    content: str
    quill: dict[str, Any] = Field(
        default_factory=dict, sa_column=Column(JSON, nullable=False)
    )
    topics: list[str] = Field(
        default_factory=list, sa_column=Column(JSON, nullable=False)
    )
    public: bool = Field(default=False, index=True)
    tenant_id: str = Field(index=True, max_length=36)
    views: int = Field(default=0)
    rating: int = Field(default=0)
    last_viewed_on: datetime | None = None
    last_update_on: datetime = Field(default_factory=utcnow)
    created_on: datetime = Field(default_factory=utcnow)

    writers: list[User] = Relationship(back_populates="sops", link_model=SopWriter)


class SopRating(SQLModel, table=True):
    __tablename__ = "sop_ratings"

    sop_id: int = Field(foreign_key="sops.id", primary_key=True, ondelete="CASCADE")
    user_id: str = Field(
        foreign_key="users.user_id", primary_key=True, ondelete="CASCADE"
    )
    value: int
    rated_on: datetime = Field(default_factory=utcnow)


class SopSearch(SQLModel, table=True):
    __tablename__ = "sop_searches"
    __table_args__ = (
        UniqueConstraint("search_key", "tenant_id", name="uq_sop_search_tenant"),
    )

    id: int | None = Field(default=None, primary_key=True)
    search: str = Field(max_length=255)
    search_key: str = Field(index=True, max_length=255)
    tenant_id: str = Field(index=True, max_length=36)
    searched_at: datetime = Field(default_factory=utcnow)


class InvitedUser(SQLModel, table=True):
    __tablename__ = "invited_users"
    __table_args__ = (
        UniqueConstraint("email", "tenant_id", name="uq_invite_email_tenant"),
    )

    id: int | None = Field(default=None, primary_key=True)
    email: str = Field(index=True, max_length=255)
    role: str = Field(default=Role.READER.value, max_length=10)
    tenant_id: str = Field(index=True, max_length=36)
    invited_on: datetime = Field(default_factory=utcnow)
    token: str = Field(
        default_factory=lambda: str(uuid.uuid4()),
        unique=True,
        index=True,
        max_length=36,
    )


class AdminMessage(SQLModel, table=True):
    __tablename__ = "admin_messages"

    id: int | None = Field(default=None, primary_key=True)
    email: str = Field(max_length=255)
    message: str
    added_at: datetime = Field(default_factory=utcnow)


class TokenBlacklist(SQLModel, table=True):
    __tablename__ = "token_blacklist"

    id: int | None = Field(default=None, primary_key=True)
    token: str = Field(unique=True, index=True)
    expire: datetime = Field(index=True)
    blacklisted_on: datetime = Field(default_factory=utcnow)


# ---------------------------------------------------------------------------
# Request/response schemas
# ---------------------------------------------------------------------------


def _lower_email(value: str) -> str:
    value = value.strip().lower()
    if value.count("@") != 1 or "." not in value.split("@", 1)[1]:
        raise ValueError("Invalid email address")
    return value


class UserOnLoginModel(BaseModel):
    email: str
    password: str

    _clean_email = field_validator("email")(_lower_email)


class UserOnRegisterModel(UserOnLoginModel):
    name: str = PydanticField(min_length=1, max_length=100)
    company: str = PydanticField(min_length=1, max_length=100)

    @field_validator("password")
    @classmethod
    def password_is_long_enough(cls, value: str) -> str:
        if len(value) < 6:
            raise ValueError("Password must have at least 6 characters")
        return value


class UserOnAvatarModel(BaseModel):
    avatar: str | None = None


class UserOnInviteModel(BaseModel):
    email: str
    role: Role

    _clean_email = field_validator("email")(_lower_email)

    @field_validator("role", mode="before")
    @classmethod
    def clean_role(cls, value: str) -> str:
        return value.lower() if isinstance(value, str) else value


class MessageAdminModel(BaseModel):
    email: str
    message: str = PydanticField(min_length=1, max_length=3000)

    _clean_email = field_validator("email")(_lower_email)


class SopOnCreateModel(BaseModel):
    title: str = PydanticField(min_length=1, max_length=255)
    purpose: str
    application: str
    topics: list[str] = []
    content: str
    quill: dict[str, Any]
    public: bool = False


class SopRatingOnPostModel(BaseModel):
    sop_id: str
    rating: bool
