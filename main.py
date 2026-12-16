import logging
import asyncio
import asyncpg

from aiogram import Bot, Dispatcher

from config import TOKEN, DSN
from start import start
from search import search
from message_router import message_router
from stop import stop
from database import Database

async def run():
    bot = Bot(TOKEN)
    dispatcher = Dispatcher()

    dispatcher.include_routers(start, search, message_router, stop)

    pool = await asyncpg.create_pool(DSN)
    await Database.init(pool)

    db = Database.get_instance()

    await dispatcher.start_polling(bot)

if __name__ == '__main__':
    logging.basicConfig(level=logging.INFO)
    asyncio.run(run())