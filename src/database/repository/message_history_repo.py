from collections.abc import Sequence
from sqlite3 import IntegrityError

from sqlalchemy import insert, select
from sqlalchemy.orm import joinedload

from database.models import LastMessageHistory, User
from database.repository.base_repo import BaseRepo
from pydantic_scemas.schemas import MessageHistory


class MessageHistoryRepo(BaseRepo[LastMessageHistory]):
    model = LastMessageHistory

    # Не совсем правильный метод, по идее надо вынести в отдельный слой так как работа с двумя моделями
    async def update_date_message(
        self,
        message_history_data: MessageHistory
    ):
        existing_user_query = select(User).where(User.telegram_id == message_history_data.tg_user_id)
        existing_user = await self._session.scalar(existing_user_query)

        if not existing_user:
            try:
                existing_user = await self._session.scalar(
                    insert(User).values(
                        username=message_history_data.username,
                        first_name=message_history_data.first_name,
                        last_name=message_history_data.last_name,
                        telegram_id=message_history_data.tg_user_id,
                    ).returning(User)
                )
                await self._session.flush()
            except IntegrityError:
                print(f"Попытка вставки дубля {message_history_data.model_dump()}")

        if not (existing_message_row := await self.get_data(
            row_filter={"user_id": existing_user.id} # type: ignore
        )):
            await self.insert_data(
                body=[{
                    "user_id": existing_user.id, # type: ignore
                    "last_message_date": message_history_data.message_date
                }]
            )
        else:
            await self.update_data(
                body={
                    "id": existing_message_row[0].id,
                    "last_message_date": message_history_data.message_date
                }
            )
        await self._session.commit()


    async def get_all_last_message(self) -> Sequence[LastMessageHistory]:
        query = select(self.model).options(
            joinedload(self.model.rel_users)
        )

        result = await self._session.scalars(query)

        return result.all()

