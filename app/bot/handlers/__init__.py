from aiogram import Router

from app.bot.handlers import orders, start

router = Router()

router.include_router(start.router)
router.include_router(orders.router)
