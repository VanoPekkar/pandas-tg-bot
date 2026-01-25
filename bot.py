import asyncio
import logging
from aiogram import Bot, Dispatcher
from aiogram.fsm.storage.redis import RedisStorage
from redis.asyncio import from_url

from config import BOT_TOKEN, REDIS_URL
from handlers import common, quiz
from database.base import engine, Base
from services.achievement_service import init_achievements

async def on_startup():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    # Initialize achievements in database
    await init_achievements()

async def main():
    logging.basicConfig(level=logging.INFO)
    
    # Redis storage for FSM
    redis = from_url(REDIS_URL)
    storage = RedisStorage(redis=redis)
    
    bot = Bot(token=BOT_TOKEN, parse_mode="HTML")
    dp = Dispatcher(storage=storage)

    dp.include_router(common.router)
    dp.include_router(quiz.router)

    await on_startup()
    
    try:
        await dp.start_polling(bot)
    finally:
        await bot.session.close()

if __name__ == "__main__":
    asyncio.run(main())
