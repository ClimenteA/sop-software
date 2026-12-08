from sqlmodel import select
from sqlmodel.ext.asyncio.session import AsyncSession

from app.models import AdminMessage


async def get_messages(session: AsyncSession) -> list[AdminMessage]:
    result = await session.exec(
        select(AdminMessage).order_by(AdminMessage.added_at.desc())
    )
    return list(result.all())


async def delete_message(session: AsyncSession, message_id: int) -> None:
    message = await session.get(AdminMessage, message_id)
    if message is not None:
        await session.delete(message)
