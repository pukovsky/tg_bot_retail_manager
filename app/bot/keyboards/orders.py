from aiogram.types import (
    InlineKeyboardButton,
    InlineKeyboardMarkup,
    KeyboardButton,
    ReplyKeyboardMarkup,
)

BTN_NEW_ORDER = "New order"
BTN_SUBMIT_ORDER = "Submit order"
BTN_CANCEL_ORDER = "Cancel order"
BTN_VIEW_ORDERS = "View orders"


def get_idle_keyboard() -> ReplyKeyboardMarkup:
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text=BTN_NEW_ORDER)],
            [KeyboardButton(text=BTN_VIEW_ORDERS)],
        ],
        resize_keyboard=True,
    )


def get_draft_keyboard() -> ReplyKeyboardMarkup:
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text=BTN_NEW_ORDER)],
            [KeyboardButton(text=BTN_VIEW_ORDERS)],
            [KeyboardButton(text=BTN_SUBMIT_ORDER)],
            [KeyboardButton(text=BTN_CANCEL_ORDER)],
        ],
        resize_keyboard=True,
    )


def get_orders_keyboard(orders: list[dict]) -> InlineKeyboardMarkup:
    buttons = [
        [
            InlineKeyboardButton(
                text=f"Order #{order['id']}",
                callback_data=f"view_order:{order['id']}",
            )
        ]
        for order in orders
    ]

    return InlineKeyboardMarkup(inline_keyboard=buttons)


def get_order_details_keyboard() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text="Back to orders",
                    callback_data="view_orders",
                )
            ]
        ]
    )
