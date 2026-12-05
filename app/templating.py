from collections.abc import Mapping

from fastapi import Request
from fastapi.templating import Jinja2Templates

templates = Jinja2Templates(directory="templates")


def _format_date(value) -> str:
    if not value:
        return ""
    if isinstance(value, str):
        return value[:10]
    return value.strftime("%Y-%m-%d")


templates.env.filters["date"] = _format_date


async def render_template(
    request: Request,
    name: str,
    context: dict | None = None,
    status_code: int = 200,
    headers: Mapping[str, str] | None = None,
    media_type: str | None = None,
):
    if context is None:
        context = {}

    context.update({"current_template": name})

    return templates.TemplateResponse(
        request,
        name=name,
        context=context,
        status_code=status_code,
        headers=headers,
        media_type=media_type,
    )
