import uuid
from datetime import timedelta

from sqlalchemy import delete
from sqlmodel import select
from sqlmodel.ext.asyncio.session import AsyncSession
from starlette.concurrency import run_in_threadpool

from app.config import settings
from app.logging import log
from app.models import (
    InvitedUser,
    Role,
    TokenBlacklist,
    User,
    UserOnAvatarModel,
    UserOnInviteModel,
    UserOnLoginModel,
    UserOnRegisterModel,
    utcnow,
)
from app.responses import CustomResponse, State
from app.security import (
    create_access_token,
    decode_token,
    hash_password,
    token_expire_date,
    verify_password,
)
from app.services import messages as messages_service
from app.services import sops as sops_service
from app.text import get_word_cloud_svg

INVITE_VALID_DAYS = 30


async def get_user_by_id(session: AsyncSession, user_id: str) -> User | None:
    return (await session.exec(select(User).where(User.user_id == user_id))).first()


async def get_tenant_owner(session: AsyncSession, tenant_id: str) -> User | None:
    return (await session.exec(select(User).where(User.tenant_id == tenant_id))).first()


async def users_exist(session: AsyncSession) -> bool:
    return (await session.exec(select(User.id).limit(1))).first() is not None


async def get_info_from_invite_token(
    session: AsyncSession, invite_token: str
) -> tuple[str, str] | None:
    invite = (
        await session.exec(select(InvitedUser).where(InvitedUser.token == invite_token))
    ).first()
    if invite is None:
        return None
    owner = await get_tenant_owner(session, invite.tenant_id)
    if owner is None:
        return None
    return owner.company, invite.email


async def login_user(session: AsyncSession, creds: UserOnLoginModel) -> CustomResponse:
    user = (await session.exec(select(User).where(User.email == creds.email))).first()
    if user is None or not verify_password(creds.password, user.password_hash):
        return CustomResponse(
            content="Invalid email or password",
            status=State.FAILED,
            status_code=400,
        )

    return CustomResponse(content=create_access_token(user.user_id))


async def logout_user(session: AsyncSession, token: str | None) -> CustomResponse:
    payload = decode_token(token) if token else None
    if payload is None:
        return CustomResponse(
            content="Invalid token", status=State.FAILED, status_code=400
        )

    already_blacklisted = (
        await session.exec(select(TokenBlacklist).where(TokenBlacklist.token == token))
    ).first()
    if already_blacklisted:
        return CustomResponse(
            content="Invalid token", status=State.FAILED, status_code=400
        )

    expire = token_expire_date(payload)
    if expire is not None:
        session.add(TokenBlacklist(token=token, expire=expire))
    await session.exec(delete(TokenBlacklist).where(TokenBlacklist.expire < utcnow()))
    return CustomResponse(content="Token blacklisted")


async def register_user(
    session: AsyncSession,
    data: UserOnRegisterModel,
    invite_token: str | None = None,
) -> CustomResponse:
    try:
        already_exists = (
            await session.exec(select(User.id).where(User.email == data.email))
        ).first()
        if already_exists:
            return CustomResponse(
                content="Email is already registered",
                status=State.FAILED,
                status_code=400,
            )

        role = Role.ADMIN
        tenant_id: str | None = None
        invite: InvitedUser | None = None

        if invite_token is not None:
            invite = (
                await session.exec(
                    select(InvitedUser).where(InvitedUser.token == invite_token)
                )
            ).first()
            if invite is None:
                return CustomResponse(
                    content="Invalid invite token",
                    status=State.FAILED,
                    status_code=400,
                )

            owner = await get_tenant_owner(session, invite.tenant_id)
            company = owner.company if owner else None
            if data.company != company or data.email != invite.email:
                await session.delete(invite)
                return CustomResponse(
                    content="Invalid values for this invite token. Token invalidated.",
                    status=State.FAILED,
                    status_code=400,
                )

            if invite.invited_on < utcnow() - timedelta(days=INVITE_VALID_DAYS):
                return CustomResponse(
                    content="Invite token expired",
                    status=State.FAILED,
                    status_code=400,
                )

            role = Role(invite.role)
            tenant_id = invite.tenant_id
        elif not settings.IS_MULTITENANT and await users_exist(session):
            return CustomResponse(
                content="New registers are available only by invites",
                status=State.FAILED,
                status_code=400,
            )

        user_id = str(uuid.uuid4())
        new_user = User(
            user_id=user_id,
            tenant_id=tenant_id or user_id,
            name=data.name,
            company=data.company,
            email=data.email,
            password_hash=hash_password(data.password),
            role=role.value,
        )
        session.add(new_user)
        if invite is not None:
            await session.delete(invite)
        await session.flush()
        return CustomResponse(content="Account created!")
    except Exception as err:  # noqa: BLE001 - API boundary, return a friendly error
        await session.rollback()
        log.exception(err)

    return CustomResponse(
        content="Email or password not valid",
        status=State.FAILED,
        status_code=400,
    )


async def add_new_user_by_admin(
    session: AsyncSession,
    admin: User,
    invited_user: UserOnInviteModel,
    invite_base_url: str,
) -> CustomResponse:
    try:
        invite = (
            await session.exec(
                select(InvitedUser).where(
                    InvitedUser.email == invited_user.email,
                    InvitedUser.tenant_id == admin.tenant_id,
                )
            )
        ).first()

        if invite is None:
            invite = InvitedUser(
                email=invited_user.email,
                role=invited_user.role.value,
                tenant_id=admin.tenant_id,
            )
        else:
            invite.role = invited_user.role.value
            invite.invited_on = utcnow()
            invite.token = str(uuid.uuid4())

        session.add(invite)
        await session.flush()

        role_label = (
            invited_user.role.value.upper()
            if invited_user.role == Role.SME
            else invited_user.role.value.capitalize()
        )
        return CustomResponse(
            content={
                "email": invite.email,
                "role": role_label,
                "url": f"{invite_base_url}{invite.token}",
            }
        )
    except Exception as err:  # noqa: BLE001 - API boundary, return a friendly error
        await session.rollback()
        log.exception(err)

    return CustomResponse(
        content="Please try again", status=State.FAILED, status_code=500
    )


async def update_avatar(
    session: AsyncSession, user: User, avatar: UserOnAvatarModel
) -> CustomResponse:
    user.avatar = avatar.avatar
    user.updated_on = utcnow()
    session.add(user)
    return CustomResponse(content="Picture uploaded")


async def delete_account(session: AsyncSession, user_id: str) -> CustomResponse:
    user = await get_user_by_id(session, user_id)
    if user is None:
        return CustomResponse(
            content="User not found", status=State.FAILED, status_code=404
        )
    if user.tenant_id == user.user_id:
        return CustomResponse(
            content="The owner of the account cannot be deleted",
            status=State.FAILED,
            status_code=400,
        )

    await session.delete(user)
    return CustomResponse(content="User was deleted")


async def get_account_context(
    session: AsyncSession, user: User, active_tab: str
) -> dict:
    users = list(
        (
            await session.exec(
                select(User)
                .where(User.tenant_id == user.tenant_id)
                .order_by(User.created_on)
            )
        ).all()
    )
    sops = await sops_service.get_user_sops(session, user)
    searches = await sops_service.get_searches(session, user.tenant_id)
    count_stats = await sops_service.get_count_stats(session, user.tenant_id)
    sops_to_improve = await sops_service.get_sops_to_improve(session, user.tenant_id)
    messages = (
        await messages_service.get_messages(session)
        if user.role == Role.ADMIN
        else []
    )

    search_cloud = None
    if searches:
        text = "".join(search.search for search in searches)
        search_cloud = await run_in_threadpool(get_word_cloud_svg, text)

    return {
        "logged": user,
        "user": user,
        "users": users,
        "sops": sops,
        "searches": searches,
        "search_cloud": search_cloud,
        "count_stats": count_stats,
        "sops_to_improve": sops_to_improve,
        "messages": messages,
        "activeTab": active_tab,
    }


__all__ = [
    "add_new_user_by_admin",
    "delete_account",
    "get_account_context",
    "get_info_from_invite_token",
    "get_tenant_owner",
    "get_user_by_id",
    "login_user",
    "logout_user",
    "register_user",
    "update_avatar",
    "users_exist",
]
