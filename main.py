import asyncio
import os
import logging

from handlers import commands, menu, create_game
from database import init_db
from dotenv import load_dotenv
from aiogram import Bot, Dispatcher


logging.basicConfig(level=logging.INFO)

load_dotenv()

bot = Bot(token=os.environ["BOT_TOKEN"])
dp = Dispatcher()


async def main():
    await init_db()

    dp.include_routers(commands.router, menu.router, create_game.router)

    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
