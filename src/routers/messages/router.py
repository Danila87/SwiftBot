import difflib
import re

import pandas as pd
from aiogram import F, Router
from aiogram.types import Message

from common_lib.google_sheet_client import swift_table_client

messages_router = Router()

CAR_NUMBER_PATTERN = (
    r"(?<!\S)[А-я]{1}\s*(?P<number>\d{3})\s*[А-я]{2}\s*(?P<region>\d{2,3})?"
)


@messages_router.message(
    F.text.regexp(pattern=CAR_NUMBER_PATTERN)
    | F.caption.regexp(pattern=CAR_NUMBER_PATTERN),
)
async def search_car(message: Message):
    users = swift_table_client.get_users()
    if not (message_text := message.caption):
        message_text = message.text

    searched_car_number = re.search(
        pattern=CAR_NUMBER_PATTERN,
        string=message_text,  # type: ignore
    )[0]  # type: ignore

    users[
        "Гос. номер вашей пушки гонки \n(если не хотите указывать весь - укажите только цифры)"
    ] = users[
        "Гос. номер вашей пушки гонки \n(если не хотите указывать весь - укажите только цифры)"
    ].apply(lambda x: x.lower().strip())

    match = difflib.get_close_matches(
        searched_car_number.lower().strip(),
        users[
            "Гос. номер вашей пушки гонки \n(если не хотите указывать весь - укажите только цифры)"
        ].to_list(),
    )

    if match:
        searched_car_user = users[
            users[
                "Гос. номер вашей пушки гонки \n(если не хотите указывать весь - укажите только цифры)"
            ]
            == match[0]
        ]
    else:
        searched_car_user = pd.DataFrame()

    await message.reply(
        text=f"{searched_car_user['Имя пользователя через @ (смотри свой профиль)'].values[0]} вас поймала полиция стиля 🔥"
        if not searched_car_user.empty
        else "Не нашел такой номер в таблице"
    )
