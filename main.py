import asyncio
import os
import logging

from handlers import commands, menu

from dotenv import load_dotenv
from aiogram import Bot, Dispatcher


logging.basicConfig(level=logging.INFO)

load_dotenv()

bot = Bot(token=os.environ["BOT_TOKEN"])
dp = Dispatcher()


async def main():
    dp.include_routers(commands.router, menu.router)

    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
