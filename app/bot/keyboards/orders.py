from aiogram.types import KeyboardButton, ReplyKeyboardMarkup


BTN_NEW_ORDER = "New order"
BTN_SUBMIT_ORDER = "Submit order"
BTN_CANCEL_ORDER = "Cancel order"
BTN_VIEW_ORDER = "View current order"


def get_idle_keyboard() -> ReplyKeyboardMarkup:
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text=BTN_NEW_ORDER)],
        ],
        resize_keyboard=True,
    )


def get_draft_keyboard() -> ReplyKeyboardMarkup:
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text=BTN_VIEW_ORDER)],
            [KeyboardButton(text=BTN_SUBMIT_ORDER)],
            [KeyboardButton(text=BTN_CANCEL_ORDER)],
        ],
        resize_keyboard=True,
    )