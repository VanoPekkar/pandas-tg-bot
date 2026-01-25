import asyncio
import logging
import os
from aiohttp import web
from aiogram import Bot, Dispatcher
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode
from aiogram.fsm.storage.redis import RedisStorage
from aiogram.fsm.storage.memory import MemoryStorage
from redis.asyncio import from_url

from config import BOT_TOKEN, REDIS_URL
from handlers import common, quiz
from database.base import engine, Base
from services.achievement_service import init_achievements

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

async def on_startup():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    await init_achievements()
    logger.info("Database initialized, achievements loaded")

async def health_check(request):
    return web.Response(text="OK")

async def run_healthcheck_server():
    """Simple HTTP server for Railway health checks"""
    app = web.Application()
    app.router.add_get("/", health_check)
    app.router.add_get("/health", health_check)
    
    port = int(os.getenv("PORT", 8080))
    runner = web.AppRunner(app)
    await runner.setup()
    site = web.TCPSite(runner, "0.0.0.0", port)
    await site.start()
    logger.info(f"Health check server started on port {port}")

async def main():
    logger.info("Starting bot...")
    logger.info(f"BOT_TOKEN exists: {bool(BOT_TOKEN)}")
    logger.info(f"REDIS_URL: {REDIS_URL}")
    
    # Try Redis, fallback to Memory storage
    try:
        redis = from_url(REDIS_URL)
        await redis.ping()
        storage = RedisStorage(redis=redis)
        logger.info("Connected to Redis")
    except Exception as e:
        logger.warning(f"Redis connection failed: {e}. Using MemoryStorage")
        storage = MemoryStorage()
    
    bot = Bot(
        token=BOT_TOKEN,
        default=DefaultBotProperties(parse_mode=ParseMode.HTML)
    )
    dp = Dispatcher(storage=storage)

    dp.include_router(common.router)
    dp.include_router(quiz.router)

    await on_startup()
    
    # Start health check server for Railway
    asyncio.create_task(run_healthcheck_server())
    
    logger.info("Bot is starting polling...")
    try:
        await dp.start_polling(bot)
    finally:
        await bot.session.close()

if __name__ == "__main__":
    asyncio.run(main())
