from collections.abc import Callable

from aiogram import BaseMiddleware
from aiogram.types import Message


class CheckAdminMiddleware(BaseMiddleware):
    """
    Мидварь для отсеивания не админов
    """
    async def __call__( # type: ignore
        self,
        handler: Callable,
        event: Message,
        data: dict,
    ):
        tg_user = await data["bot"].get_chat_member(
            chat_id=data["event_context"].chat_id,
            user_id=data["event_context"].user_id
        )
        if tg_user.status not in ("creator", "administrator"):
            await event.delete()
            return

        return await handler(event, data)