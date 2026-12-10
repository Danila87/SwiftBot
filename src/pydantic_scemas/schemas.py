import datetime

from pydantic import BaseModel


class MessageHistory(BaseModel):
    """
    Модель для создания и получения данных по последнему сообщению пользователя
    """

    tg_user_id: int

    message_date: datetime.datetime

    username: str
    first_name: str | None = None
    last_name: str | None = None
