import datetime

import pandas as pd
from aiogram import Router
from aiogram.filters import Command
from aiogram.types import FSInputFile, Message

from common_lib.google_sheet_client import swift_table_client
from common_lib.telethon_client import telethon_client
from config import environment_configuration
from database.repository.message_history_repo import MessageHistoryRepo
from database.session import sqlite_session_maker
from pydantic_scemas.schemas import MessageHistory
from routers.admin_commands.middlewares import CheckAdminMiddleware

admin_commands_router = Router()
admin_commands_router.message.middleware(CheckAdminMiddleware())


def normalize_series_username(
    usernames: pd.Series
) -> set:
    data = usernames[~usernames.isin(["", "none", "nan"])].dropna()
    data = data.apply(lambda username: f"@{username.lower().strip()}")

    return set(data)


@admin_commands_router.message(Command("check_users_login"))
async def check_users(
    message: Message,
):
    users_df = swift_table_client.get_users()
    users_df = users_df[~users_df["Имя пользователя через @ (смотри свой профиль)"].isin(environment_configuration.ignore_users)]

    users_without_username = users_df[
        (
            users_df["Имя пользователя через @ (смотри свой профиль)"] == '')
        | (
            users_df["Имя пользователя через @ (смотри свой профиль)"].isna()
           )
    ]

    users_without_username_message = f"У следующих пользователей отсутствует username в таблице: {', '.join(users_without_username['Никнейм в телеге'].values.tolist())}" # type: ignore

    await message.answer(users_without_username_message)


@admin_commands_router.message(Command("get_users_car_number"))
async def get_users_car_number(
    message: Message,
):
    pass


@admin_commands_router.message(Command("get_sheet_report"))
async def get_sheet_report(
    message: Message,
):

    users_result = {
        "in_group_not_table_users": {
            "data": [],
            "message": "Пользователи которые есть в группе но нет в таблице:"
        },
        "not_group_in_table_users": {
            "data": [],
            "message": "Пользователи которые есть в таблице но нет в группе:"
        }
    }

    main_group_users_df = await telethon_client.get_chat_users(
        chat_id=environment_configuration.tg_main_group_id
    )
    main_group_users_df = main_group_users_df[~main_group_users_df["username"].isin(environment_configuration.ignore_users)]

    main_group_users_set = normalize_series_username(
        usernames=main_group_users_df["username"]
    )

    sheet_users_df = swift_table_client.get_users()
    sheet_users_set = normalize_series_username(
        usernames=sheet_users_df["Имя пользователя через @ (смотри свой профиль)"].apply(lambda username: username.replace("@", ""))
    )

    users_result["in_group_not_table_users"]["data"] = list(main_group_users_set - sheet_users_set)
    users_result["not_group_in_table_users"]["data"] = list(sheet_users_set - main_group_users_set)

    for users_type in users_result.values():
        await message.answer(
            f"{users_type['message']} {', '.join(users_type['data']) if users_type['data'] else 'Не обнаружено'}"
        )

    await message.answer(
        "Ссылка на таблицу - https://clck.ru/3T2tEh"
    )


@admin_commands_router.message(Command("get_trade_report"))
async def get_trade_report(
    message: Message,
):
    main_group_users_df = await telethon_client.get_chat_users(
        chat_id=environment_configuration.tg_main_group_id
    )
    main_group_users_set = normalize_series_username(
        usernames=main_group_users_df["username"]
    )

    trade_group_users_df = await telethon_client.get_chat_users(
        chat_id=environment_configuration.tg_trade_group_id
    )
    trade_group_users_set = normalize_series_username(
        usernames=trade_group_users_df["username"]
    )

    trade_group_not_join_users = list(main_group_users_set - trade_group_users_set)

    await message.answer(
        f"Пользователи которые есть в основной группе но нет в барахолке: {', '.join(trade_group_not_join_users) if trade_group_not_join_users else 'Не обнаружено'}"
    )

@admin_commands_router.message(Command("status"))
async def health_status(
    message: Message,
):
    photo = FSInputFile("resources/status.jpg")

    await message.answer_photo(
        photo=photo,
        caption="Я устал работать, босс."
    )

@admin_commands_router.message(Command("get_user_messages_statistic"))
async def get_user_messages_statistic(
    message: Message,
):
    async with sqlite_session_maker() as session:
        message_history_repo = MessageHistoryRepo(
            session=session
        )
        last_date_messages = await message_history_repo.get_all_last_message()

    last_date_messages = pd.DataFrame({
        "tg_user_id": row.rel_users.telegram_id,
        "message_last_date": row.last_message_date
    } for row in last_date_messages )

    group_users_df = await telethon_client.get_chat_users(
        chat_id=environment_configuration.tg_main_group_id
    )

    stats = pd.merge(
        left=group_users_df[["id", "username"]],
        right=last_date_messages,
        how="left",
        left_on="id",
        right_on="tg_user_id",
    )

    reports = []

    stats["days_ago"] = (datetime.datetime.now(tz=datetime.UTC)-stats['message_last_date']).dt.days
    stats.sort_values("days_ago", ascending=False, inplace=True)

    for index, row in stats.iterrows():
        if not pd.isna(row["message_last_date"]):
            reports.append(f"Пользователь @{row['username']}. Прошло дней с прошлого сообщения: {int(row['days_ago'])}")
        else:
            reports.append(f"Пользователь @{row['username']} ни разу не писал")

    messages_stat = ["\n".join(reports[i: i + 40]) for i in range(0, len(reports), 40)]

    for stat_row in messages_stat:
        await message.answer(f"\n{stat_row}")

@admin_commands_router.message(Command("deep_scan_message_history"))
async def deep_scan(
    message: Message,
):
    """
    Просканировать все сообщения и получить последнее написанное сообщение каждого пользователя
    """

    group_users_df = await telethon_client.get_chat_users(
        chat_id=environment_configuration.tg_main_group_id
    )

    last_messages_stat = await telethon_client.get_last_user_messages(
        chat_id=environment_configuration.tg_main_group_id,
        user_count=len(group_users_df),
    )

    async with sqlite_session_maker() as session:
        message_repo = MessageHistoryRepo(
            session=session,
        )
        for _, row in last_messages_stat.iterrows():
            if pd.isna(row["username"]):
                continue

            try:
                await message_repo.update_date_message(
                    message_history_data=MessageHistory(
                        tg_user_id=row["tg_user_id"],
                        message_date=row["message_date"],
                        username=row["username"],
                        first_name=None if pd.isna(row["first_name"]) else row["first_name"],
                        last_name=None if pd.isna(row["last_name"]) else row["last_name"],
                    )
                )
            except Exception as e:  # noqa: BLE001, F841, S110
                pass
    await message.reply(
        "Данные получены и занесены в таблицы. Можете получить отчет воспользовавшись командой /get_user_messages_statistic"
    )
