from sqlalchemy import select

from database.repository.base_repo import BaseRepo
from database.models import LastMessageHistory, User
from pydantic_scemas.schemas import MessageHistory


class MessageHistoryRepo(BaseRepo[LastMessageHistory]):
    model = LastMessageHistory

    async def update_date_message(self, message_history_data: MessageHistory):
        existing_user_query = select(User).where(
            User.telegram_id == message_history_data.tg_user_id
        )
        existing_user = await self._session.scalar(existing_user_query)

        pass
        if not existing_user.all():
            pass

        pass

    async def get_all_last_message(self):
        pass
