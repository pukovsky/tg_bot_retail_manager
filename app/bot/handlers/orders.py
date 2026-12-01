import asyncio

from aiogram import F, Router
from aiogram.types import CallbackQuery, Message
from sqlalchemy.orm import sessionmaker

from app.bot.keyboards.orders import (
    BTN_CANCEL_ORDER,
    BTN_NEW_ORDER,
    BTN_SUBMIT_ORDER,
    BTN_VIEW_ORDERS,
    get_draft_keyboard,
    get_idle_keyboard,
    get_order_details_keyboard,
    get_orders_keyboard,
)
from app.services.orders import (
    cancel_order,
    create_draft_order,
    get_client_orders,
    get_order_details,
    save_order_message,
    submit_order,
)

router = Router()


async def show_client_orders(
    message: Message,
    telegram_user_id: int,
    session_factory: sessionmaker,
):
    orders = await asyncio.to_thread(
        get_client_orders,
        session_factory,
        telegram_user_id,
        10,
    )

    if orders is None:
        await message.answer(
            "You don't have access to view orders.",
            reply_markup=get_idle_keyboard(),
        )
        return

    if not orders:
        await message.answer(
            "Your organization doesn't have any orders yet.",
            reply_markup=get_idle_keyboard(),
        )
        return

    response = ["Your organization's recent orders:\n"]

    for order in orders:
        response.append(
            f"#{order['id']} | {order['status']} | "
            f"{order['created_at']:%d.%m.%Y} | "
            f"{order['created_by']}"
        )

    await message.answer(
        "\n".join(response),
        reply_markup=get_orders_keyboard(orders),
    )


@router.message(lambda message: message.text == BTN_NEW_ORDER)
async def create_order_handler(
    message: Message,
    session_factory: sessionmaker,
):
    telegram_user_id = message.from_user.id

    order_id, created, status = await asyncio.to_thread(
        create_draft_order,
        session_factory,
        telegram_user_id,
    )

    if status == "no_access":
        response = "You don't have access to create orders."
        keyboard = get_idle_keyboard()

    elif created:
        response = (
            f"Your order #{order_id} is started! Send me the products and quantities."
        )
        keyboard = get_draft_keyboard()

    else:
        response = f"You already have an active order #{order_id}. You can continue adding products."
        keyboard = get_draft_keyboard()

    await message.answer(response, reply_markup=keyboard)


@router.message(lambda message: message.text == BTN_SUBMIT_ORDER)
async def submit_order_handler(
    message: Message,
    session_factory: sessionmaker,
):
    telegram_user_id = message.from_user.id

    result = await asyncio.to_thread(
        submit_order,
        session_factory,
        telegram_user_id,
    )

    if result == "submitted":
        response = "Your order has been submitted!"

    elif result == "empty":
        response = "Your order is empty. Please add some messages first."

    else:
        response = "You don't have an active order to submit."

    await message.answer(
        response,
        reply_markup=get_draft_keyboard(),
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


@router.message(lambda message: message.text == BTN_VIEW_ORDERS)
async def view_orders_handler(
    message: Message,
    session_factory: sessionmaker,
):
    await show_client_orders(
        message,
        message.from_user.id,
        session_factory,
    )


@router.callback_query(F.data.startswith("view_order:"))
async def view_order_details_handler(
    callback: CallbackQuery,
    session_factory: sessionmaker,
):
    order_id = int(callback.data.split(":")[1])

    order = await asyncio.to_thread(
        get_order_details,
        session_factory,
        callback.from_user.id,
        order_id,
    )

    if order is None:
        await callback.answer(
            "Order not found or access denied.",
            show_alert=True,
        )
        return

    messages = "\n".join(
        f"• {message['text']}" for message in order["messages"] if message["text"]
    )

    response = (
        f"Order #{order['id']}\n\n"
        f"Status: {order['status']}\n"
        f"Created by: {order['created_by']}\n"
        f"Created at: {order['created_at']:%d.%m.%Y}\n\n"
        f"Messages:\n{messages or 'No messages'}"
    )

    await callback.message.answer(
        response,
        reply_markup=get_order_details_keyboard(),
    )

    await callback.answer()


@router.callback_query(F.data == "view_orders")
async def back_to_orders_handler(
    callback: CallbackQuery,
    session_factory: sessionmaker,
):
    await callback.answer()
    await show_client_orders(
        callback.message,
        callback.from_user.id,
        session_factory,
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
