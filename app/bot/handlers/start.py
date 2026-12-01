from aiogram import Router
from aiogram.filters import CommandStart
from aiogram.types import Message

from app.bot.keyboards.orders import get_idle_keyboard

router = Router()


@router.message(CommandStart())
async def start_handler(message: Message):
    await message.answer(
        "Welcome! You can create a new order using the button below.",
        reply_markup=get_idle_keyboard(),
    )
