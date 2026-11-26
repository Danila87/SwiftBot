from typing import Callable, Dict

from aiogram import BaseMiddleware
from aiogram.types import ChatMemberUpdated, Message
from sqlalchemy.ext.asyncio import AsyncSession

from common_lib.google_sheet_client import swift_table_client

from config import environment_configuration

from database.repository.message_history_repo import MessageHistoryRepo
from database.session import sqlite_session_maker

from pydantic_scemas.schemas import MessageHistory

class NewUserMiddleware(BaseMiddleware):
    """
    Мидварь для отсеивания тех юзеров, которые уже есть в таблице, но добавлены в беседу повторно.
    Также отсеивает все события добавления/удаления в группу барахолку.
    """
    async def __call__(
        self,
        handler: Callable,
        event: ChatMemberUpdated,
        data: Dict
    ):
        if event.chat.id == int(environment_configuration.tg_trade_group_id):
            return

        if event.new_chat_member.status == "member":
            users_df = swift_table_client.get_users()

            if not (
                cur_user := users_df[
                    users_df["Имя пользователя через @ (смотри свой профиль)"] == f"@{event.new_chat_member.user.username}"]
            ).empty:
                return

        return await handler(event, data)

class MessageHistoryMiddleware(BaseMiddleware):
    """
    Мидлварь для сбора статистики даты последнего сообщения
    """
    async def __call__(
        self,
        handler: Callable,
        event: Message,
        data: Dict
    ):
        message_data = MessageHistory(
            tg_user_id=event.from_user.id,
            message_date=event.date,
            username=event.from_user.username,
            first_name=event.from_user.first_name,
            last_name=event.from_user.last_name,
        )

        async with sqlite_session_maker() as session:
            message_repo = MessageHistoryRepo(
                session=session,
            )
            try:
                await message_repo.update_date_message(
                    message_history_data=message_data
                )
            except Exception:
                pass
            finally:
                return await handler(event, data)