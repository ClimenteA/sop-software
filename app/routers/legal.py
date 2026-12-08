from fastapi import APIRouter, Request, Response
from fastapi.responses import HTMLResponse, RedirectResponse

from app.dependencies import AdminUser, SessionDep
from app.models import AdminMessage, MessageAdminModel
from app.responses import CustomResponse, with_status
from app.services import messages as messages_service
from app.templating import render_template

router = APIRouter(prefix="/sop", tags=["legal"])


@router.get("/contact", response_class=HTMLResponse)
async def get_contact_template(request: Request):
    return await render_template(request, "sop/contact.html")


@router.post("/contact", response_model=CustomResponse)
async def save_message_for_admin(
    message: MessageAdminModel, response: Response, session: SessionDep
):
    session.add(AdminMessage(**message.model_dump()))
    return with_status(CustomResponse(content="Message sent"), response)


@router.get("/delete-admin-message/{message_id}")
async def delete_admin_message(
    message_id: int, user: AdminUser, session: SessionDep
):
    await messages_service.delete_message(session, message_id)
    return RedirectResponse("/sop/my-account?activeTab=messages#tabs", status_code=302)


@router.get("/about", response_class=HTMLResponse)
async def sop_get_about_us_template(request: Request):
    return await render_template(request, "sop/pabout.html")


@router.get("/cookies", response_class=HTMLResponse)
async def sop_get_cookies_template(request: Request):
    return await render_template(request, "sop/pcookies.html")


@router.get("/gdpr", response_class=HTMLResponse)
async def sop_get_gdpr_template(request: Request):
    return await render_template(request, "sop/pgdpr.html")


@router.get("/toc", response_class=HTMLResponse)
async def sop_get_toc_template(request: Request):
    return await render_template(request, "sop/ptoc.html")


@router.get(
    "/increase-productivity-with-standard-operating-procedure-sop-software",
    response_class=HTMLResponse,
)
async def sop_why_sop_template(request: Request):
    return await render_template(request, "sop/why_sop.html")
