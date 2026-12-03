import datetime
from typing import Optional

from pydantic import BaseModel


class MessageHistory(BaseModel):
    """
    Модель для создания и получения данных по последнему сообщению пользователя
    """
    tg_user_id: int

    message_date: datetime.datetime

    username: str
    first_name: Optional[str] = None
    last_name: Optional[str] = None
