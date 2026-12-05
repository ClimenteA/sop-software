from typing import Annotated

from fastapi import Cookie, Depends, HTTPException, status
from sqlmodel import select
from sqlmodel.ext.asyncio.session import AsyncSession

from app.db import get_session
from app.models import Role, TokenBlacklist, User
from app.security import decode_token

SessionDep = Annotated[AsyncSession, Depends(get_session)]


async def get_optional_user(
    session: SessionDep,
    token: Annotated[str | None, Cookie()] = None,
) -> User | None:
    """Return the logged in user, or None for anonymous visitors."""
    if not token:
        return None

    payload = decode_token(token)
    if payload is None or not payload.get("sub"):
        return None

    blacklisted = await session.exec(
        select(TokenBlacklist).where(TokenBlacklist.token == token)
    )
    if blacklisted.first():
        return None

    result = await session.exec(select(User).where(User.user_id == payload["sub"]))
    return result.first()


OptionalUser = Annotated[User | None, Depends(get_optional_user)]


async def get_current_user(user: OptionalUser) -> User:
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Please login first",
        )
    return user


CurrentUser = Annotated[User, Depends(get_current_user)]


def require_role(*roles: Role):
    async def role_checker(user: CurrentUser) -> User:
        if user.role not in roles:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You don't have permission to do this",
            )
        return user

    return role_checker


WriterUser = Annotated[User, Depends(require_role(Role.ADMIN, Role.SME))]
AdminUser = Annotated[User, Depends(require_role(Role.ADMIN))]
