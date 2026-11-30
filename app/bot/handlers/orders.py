import asyncio

from aiogram import Router
from aiogram.types import Message
from sqlalchemy.orm import Session, sessionmaker

from app.bot.keyboards.orders import (
    BTN_NEW_ORDER,
    BTN_SUBMIT_ORDER,
    BTN_CANCEL_ORDER,
    BTN_VIEW_ORDER,
    get_idle_keyboard,
    get_draft_keyboard,
)
from app.services.orders import (
    create_draft_order,
    save_order_message,
    submit_order,
    cancel_order,
    get_draft_order,
)

router = Router()

@router.message(lambda message: message.text == BTN_NEW_ORDER)
async def create_order_handler(
    message: Message,
    session_factory: sessionmaker,
):
    telegram_user_id = message.from_user.id

    order_id, created = await asyncio.to_thread(
        create_draft_order,
        session_factory,
        telegram_user_id,
    )

    if created:
        response = f"Your order #{order_id} is started! Send me the products and quantities."
    else:
        response = f"You already have an active order #{order_id}. You can continue adding products."

    await message.answer(
        response,
        reply_markup=get_draft_keyboard(),
    )

@router.message(lambda message: message.text == BTN_SUBMIT_ORDER)
async def submit_order_handler(
    message: Message,
    session_factory: sessionmaker,
):
    telegram_user_id = message.from_user.id

    submitted = await asyncio.to_thread(
        submit_order,
        session_factory,
        telegram_user_id,
    )

    if submitted:
        response = "Your order has been submitted!"
    else:
        response = "You don't have an active order to submit."

    await message.answer(
        response,
        reply_markup=get_idle_keyboard(),
    )

@router.message(lambda message: message.text == BTN_CANCEL_ORDER)
async def cancel_order_handler(
    message: Message,
    session_factory: sessionmaker,
):
    telegram_user_id = message.from_user.id

    cancelled = await asyncio.to_thread(
        cancel_order,
        session_factory,
        telegram_user_id,
    )

    if cancelled:
        response = "Your order has been cancelled."
    else:
        response = "You don't have an active order to cancel."

    await message.answer(
        response,
        reply_markup=get_idle_keyboard(),
    )

@router.message(lambda message: message.text == BTN_VIEW_ORDER)
async def view_order_handler(
    message: Message,
    session_factory: sessionmaker,
):
    order = await asyncio.to_thread(
        get_draft_order,
        session_factory,
        message.from_user.id,
    )

    if order is None:
        await message.answer(
            "You don't have an active order.",
            reply_markup=get_idle_keyboard(),
        )
        return

    messages = "\n".join(
        f"• {text}" for text in order["messages"]
    )

    await message.answer(
        f"Your current order #{order['id']}:\n\n{messages}",
        reply_markup=get_draft_keyboard(),
    )

@router.message()
async def receive_order_message(
    message: Message,
    session_factory: sessionmaker,
):
    telegram_user_id = message.from_user.id

    if not message.text:
        await message.answer(
            "For now, I can only process text messages.",
        )
        return

    saved = await asyncio.to_thread(
        save_order_message,
        session_factory,
        telegram_user_id,
        message.text,
        message.message_id,
    )

    if saved:
        await message.answer(
            "Message was added. You can add anything else.",
            reply_markup=get_draft_keyboard(),
        )
    else:
        await message.answer(
            "To start an order, please press New order.",
            reply_markup=get_idle_keyboard(),
        )

