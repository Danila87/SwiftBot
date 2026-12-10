import pandas as pd
from telethon import TelegramClient

from config import environment_configuration


class TelethonClient:
    def __init__(
        self,
        api_id: int,
        api_hash: str,
    ):
        self._api_id = api_id
        self._api_hash = api_hash
        self._client = TelegramClient(
            "Danila87",
            api_id=api_id,
            api_hash=api_hash,
        )

    async def get_chat_users(
        self,
        chat_id: int,
    ) -> pd.DataFrame:
        """
        Получить пользователей группы в виде датафрейма
        :param chat_id: id чата. Обязательно с -100 в начале
        :return: pd.DataFrame - список пользователей чата
        """
        async with self._client as client:
            user_list = []
            users = await client.get_participants(chat_id)
            for user in users:
                user_list.append(user.to_dict())

        return pd.DataFrame(user_list)

    async def get_last_user_messages(
        self, chat_id: int, user_count: int
    ) -> pd.DataFrame:
        """
        Получить историю сообщений в чате
        :param chat_id: id чата. Обязательно с -100 в начале
        :return: pd.DataFrame - список пользователей чата
        """

        last_messages = {}

        async with self._client as client:
            async for message in client.iter_messages(
                entity=chat_id,
            ):
                if message.sender.id not in last_messages.keys():  # noqa: SIM118
                    last_messages[message.sender.id] = {
                        "tg_user_id": message.sender.id,
                        "username": message.sender.username,
                        "first_name": message.sender.first_name,
                        "last_name": message.sender.last_name,
                        "message_date": message.date,
                    }

                if user_count == len(last_messages):
                    break

        return pd.DataFrame.from_dict(last_messages, orient="index")


telethon_client = TelethonClient(
    api_id=environment_configuration.tg_api_id,
    api_hash=environment_configuration.tg_api_hash,
)
