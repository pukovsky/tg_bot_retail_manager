import asyncio
import logging
import os

from aiogram import Bot, Dispatcher
from dotenv import load_dotenv

from app.bot.handlers import router
from app.db import SessionLocal


async def main() -> None:
    logging.basicConfig(level=logging.INFO)
    load_dotenv()

    token = os.getenv("TELEGRAM_BOT_TOKEN")

    if not token:
        raise RuntimeError(
            "There is no environment variable TELEGRAM_BOT_TOKEN"
        )

    bot = Bot(token=token)

    dp = Dispatcher()
    dp["session_factory"] = SessionLocal
    dp.include_router(router)

    try:
        await dp.start_polling(bot)
    finally:
        await bot.session.close()


if __name__ == "__main__":
    asyncio.run(main())