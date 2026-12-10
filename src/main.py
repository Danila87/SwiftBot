import asyncio
import logging

from aiogram import Bot, Dispatcher
from aiogram.fsm.storage.memory import MemoryStorage

from config import environment_configuration
from routers import (
    admin_commands_router,
    commands_router,
    events_router,
    messages_router,
)

logging.basicConfig(level=logging.INFO)

bot = Bot(token=environment_configuration.bot_token)

dp = Dispatcher(
    storage=MemoryStorage(),
)

dp.include_routers(
    commands_router, admin_commands_router, events_router, messages_router
)


async def main():

    logging.info("Бот запущен")  # noqa: LOG015
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
