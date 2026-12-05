from typing import Annotated

from fastapi import APIRouter, Cookie, Request, Response
from fastapi.responses import HTMLResponse, RedirectResponse

from app.config import settings
from app.dependencies import AdminUser, CurrentUser, OptionalUser, SessionDep
from app.models import (
    UserOnAvatarModel,
    UserOnInviteModel,
    UserOnLoginModel,
    UserOnRegisterModel,
)
from app.responses import CustomResponse, State, with_status
from app.services import users as users_service
from app.templating import render_template

router = APIRouter(prefix="/sop", tags=["users"])

TOKEN_COOKIE_MAX_AGE = 60 * 60 * 24 * 730


@router.get("/login", response_class=HTMLResponse)
async def get_login_template(request: Request, user: OptionalUser):
    if user is not None:
        return RedirectResponse("/sop/my-account", status_code=302)
    return await render_template(request, "sop/login.html", context={"logged": user})


@router.post("/login", response_model=CustomResponse)
async def login_user(
    creds: UserOnLoginModel,
    request: Request,
    response: Response,
    session: SessionDep,
):
    result = await users_service.login_user(session, creds)
    response.status_code = result.status_code
    if result.status == State.SUCCESS:
        response.set_cookie(
            key="token",
            value=result.content,
            max_age=TOKEN_COOKIE_MAX_AGE,
            httponly=True,
            samesite="lax",
            secure=request.url.scheme == "https",
        )
    return result


@router.get("/logout")
async def logout_user(
    session: SessionDep,
    response: Response,
    as_json: bool = False,
    token: Annotated[str | None, Cookie()] = None,
):
    result = await users_service.logout_user(session, token)
    if as_json:
        return with_status(result, response)
    response = RedirectResponse("/sop/login", status_code=302)
    response.delete_cookie("token")
    return response


@router.get("/register", response_class=HTMLResponse)
async def get_register_template(
    request: Request,
    session: SessionDep,
    user: OptionalUser,
    invite_token: str | None = None,
    token: Annotated[str | None, Cookie()] = None,
):
    if user is not None:
        if invite_token is not None:
            await users_service.logout_user(session, token)
        else:
            return RedirectResponse("/sop/my-account", status_code=302)

    company, invited_email = None, None
    if invite_token is not None:
        info = await users_service.get_info_from_invite_token(session, invite_token)
        if info is None:
            return RedirectResponse("/sop/register", status_code=302)
        company, invited_email = info

    if (
        not settings.IS_MULTITENANT
        and invite_token is None
        and await users_service.users_exist(session)
    ):
        return RedirectResponse("/sop/login", status_code=302)

    return await render_template(
        request,
        "sop/register.html",
        context={
            "logged": user,
            "invite_token": invite_token,
            "company": company,
            "email": invited_email,
            "demo_account": settings.DEMO_ACCOUNT,
        },
    )


@router.post("/register", response_model=CustomResponse)
async def register_user(
    user: UserOnRegisterModel,
    response: Response,
    session: SessionDep,
    invite_token: str | None = None,
):
    result = await users_service.register_user(session, user, invite_token)
    return with_status(result, response)


@router.get("/add-new-user", response_class=HTMLResponse)
async def get_add_new_user_template(request: Request, user: AdminUser):
    return await render_template(
        request, "sop/add_new_user.html", context={"logged": user}
    )


@router.post("/add-new-user", response_model=CustomResponse)
async def add_new_user_by_admin(
    invited_user: UserOnInviteModel,
    request: Request,
    response: Response,
    user: AdminUser,
    session: SessionDep,
):
    invite_base_url = str(request.base_url).rstrip("/") + "/sop/register?invite_token="
    result = await users_service.add_new_user_by_admin(
        session, user, invited_user, invite_base_url
    )
    return with_status(result, response)


@router.get("/update-account", response_class=HTMLResponse)
async def get_update_account_template(request: Request, user: CurrentUser):
    return await render_template(
        request,
        "sop/account_update.html",
        context={"logged": user, "user": user},
    )


@router.put("/update-account", response_model=CustomResponse)
async def update_account(
    avatar: UserOnAvatarModel,
    response: Response,
    user: CurrentUser,
    session: SessionDep,
):
    result = await users_service.update_avatar(session, user, avatar)
    return with_status(result, response)


@router.get("/delete-account")
async def delete_own_account(user: CurrentUser, session: SessionDep):
    result = await users_service.delete_account(session, user.user_id)
    if result.status != State.SUCCESS:
        return RedirectResponse("/sop/my-account", status_code=302)

    response = RedirectResponse("/sop/login", status_code=302)
    response.delete_cookie("token")
    return response


@router.get("/delete-account/{user_id_to_delete}")
async def delete_account_by_admin(
    user_id_to_delete: str, user: AdminUser, session: SessionDep
):
    await users_service.delete_account(session, user_id_to_delete)
    return RedirectResponse("/sop/my-account?activeTab=users#tabs", status_code=302)


@router.get("/my-account", response_class=HTMLResponse)
async def get_account_template(
    request: Request,
    user: CurrentUser,
    session: SessionDep,
    activeTab: str = "stats",
):
    context = await users_service.get_account_context(session, user, activeTab)
    return await render_template(request, "sop/account.html", context=context)
