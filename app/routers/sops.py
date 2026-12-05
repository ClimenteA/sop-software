import base64
import os
from pathlib import Path
from urllib.parse import urlencode

from fastapi import APIRouter, Request, Response, UploadFile
from fastapi.responses import FileResponse, HTMLResponse, RedirectResponse
from starlette.concurrency import run_in_threadpool

from app.config import settings
from app.dependencies import CurrentUser, OptionalUser, SessionDep, WriterUser
from app.models import (
    Role,
    SopOnCreateModel,
    SopRatingOnPostModel,
    User,
)
from app.responses import CustomResponse, State, with_status
from app.services import sops as sops_service
from app.storage import save_image
from app.templating import render_template

router = APIRouter(prefix="/sop", tags=["sops"])

NOT_FOUND_IMAGE = "./public/notimg.svg"


def _is_writer(user: User | None) -> bool:
    return user is not None and user.role in (Role.ADMIN, Role.SME)


def _page_url(page: int, topic: str | None, search: str | None) -> str:
    query = urlencode(
        {"page": max(page, 1), "topic": topic or "", "search": search or ""}
    )
    return f"/sop/sops?{query}"


@router.get("/add-sop", response_class=HTMLResponse)
async def get_add_sop_template(request: Request, user: WriterUser, session: SessionDep):
    all_topics = await sops_service.get_topics(session, user.tenant_id)
    return await render_template(
        request,
        "sop/add_sop.html",
        context={
            "logged": user,
            "sop": None,
            "is_writer": True,
            "all_topics": all_topics,
        },
    )


@router.post("/add-sop", response_model=CustomResponse)
async def create_sop(sop: SopOnCreateModel, user: WriterUser, session: SessionDep):
    return await sops_service.create_sop(session, user, sop)


@router.get("/view-sop/{sop_id}")
async def get_sop_view_template(
    request: Request,
    sop_id: str,
    user: OptionalUser,
    session: SessionDep,
):
    result = await sops_service.get_sop_by_id(session, sop_id, user, count_view=True)
    if result is None:
        return RedirectResponse("/sop/sops", status_code=302)

    return await render_template(
        request,
        "sop/sop_view.html",
        context={"sop": result, "logged": user, "is_writer": _is_writer(user)},
    )


@router.get("/sop-json/{sop_id}")
async def get_sop_json(sop_id: str, user: OptionalUser, session: SessionDep):
    result = await sops_service.get_sop_by_id(session, sop_id, user, count_view=True)
    if result is None:
        return CustomResponse(
            status=State.FAILED, content="SOP not found", status_code=404
        )
    return CustomResponse(status=State.SUCCESS, content=result, status_code=200)


@router.post("/rate-sop", response_model=CustomResponse)
async def rate_sop(
    rating: SopRatingOnPostModel,
    response: Response,
    user: OptionalUser,
    session: SessionDep,
):
    result = await sops_service.rate_sop(session, user, rating)
    return with_status(result, response)


@router.get("/update-sop/{sop_id}")
async def get_sop_update_template(
    request: Request,
    sop_id: str,
    user: WriterUser,
    session: SessionDep,
):
    result = await sops_service.get_sop_by_id(session, sop_id, user)
    if result is None:
        return RedirectResponse("/sop/sops", status_code=302)

    all_topics = await sops_service.get_topics(session, user.tenant_id)
    return await render_template(
        request,
        "sop/add_sop.html",
        context={
            "sop": result,
            "logged": user,
            "is_writer": True,
            "all_topics": all_topics,
        },
    )


@router.put("/update-sop/{sop_id}", response_model=CustomResponse)
async def update_sop(
    sop_id: str,
    sop: SopOnCreateModel,
    response: Response,
    user: WriterUser,
    session: SessionDep,
):
    result = await sops_service.update_sop(session, user, sop_id, sop)
    return with_status(result, response)


@router.get("/sops", response_class=HTMLResponse)
async def get_sops_response(
    request: Request,
    user: OptionalUser,
    session: SessionDep,
    page: int = 1,
    search: str | None = None,
    topic: str | None = None,
):
    sops = await sops_service.get_sops(session, page, search, topic, user)
    # The search matched an exact title slug: go straight to that SOP.
    if isinstance(sops, dict):
        return RedirectResponse(f"/sop/view-sop/{sops['sop_id']}", status_code=302)

    tenant_id = user.tenant_id if user else None
    topics = await sops_service.get_topics(session, tenant_id)
    all_titles = await sops_service.get_titles(session, tenant_id)

    return await render_template(
        request,
        "sop/sops.html",
        context={
            "sops": sops,
            "logged": user,
            "page": page,
            "search": search,
            "topics": topics,
            "all_titles": all_titles,
            "selected_topic": topic,
            "next_page_url": _page_url(page + 1, topic, search),
            "prev_page_url": _page_url(page - 1, topic, search),
        },
    )


@router.post("/image-to-base64")
async def image_to_base64(images: list[UploadFile], user: CurrentUser):
    image_path = await run_in_threadpool(save_image, images[0], "sop")
    if image_path is None:
        return CustomResponse(
            status=State.FAILED, content="Invalid image", status_code=400
        )
    raw = await run_in_threadpool(Path(image_path).read_bytes)
    return f"data:image/*;base64,{base64.b64encode(raw).decode()}"


@router.get("/images/{image_name}", response_class=FileResponse)
async def sop_get_image_from_storage(
    image_name: str,
    user: OptionalUser,
    session: SessionDep,
):
    public_img = await sops_service.image_is_public(session, image_name)
    if not public_img and user is None:
        return FileResponse(NOT_FOUND_IMAGE, status_code=404)

    safe_name = os.path.basename(image_name)
    filepath = settings.storage_path / "sop" / safe_name
    if safe_name == image_name and os.path.exists(filepath):
        return FileResponse(filepath, status_code=200)

    return FileResponse(NOT_FOUND_IMAGE, status_code=404)


@router.post("/upload-image")
async def upload_image(images: list[UploadFile], user: CurrentUser):
    image_path = await run_in_threadpool(save_image, images[0], "sop")
    if image_path is None:
        return CustomResponse(
            status=State.FAILED, content="Invalid image", status_code=400
        )
    return f"/sop/images/{os.path.basename(image_path)}"


@router.get("/delete-sop/{sop_id}")
async def delete_sop(sop_id: str, user: WriterUser, session: SessionDep):
    await sops_service.delete_sop(session, user, sop_id)
    return RedirectResponse("/sop/sops", status_code=302)
