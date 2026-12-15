from aiogram.types import (
    InlineKeyboardMarkup,
    InlineKeyboardButton,
)

main_keyboard = InlineKeyboardMarkup(
    inline_keyboard=[
        [
            InlineKeyboardButton(
                text="🎁 Создать игру",
                callback_data="create_game"
            )
        ],
        [
            InlineKeyboardButton(
                text="🎄 Мои игры",
                callback_data="my_games"
            )
        ],
        [
            InlineKeyboardButton(
                text="🔗 Присоединиться",
                callback_data="join_game"
            )
        ]
    ]
)

back_keyboard = InlineKeyboardMarkup(
    inline_keyboard=[
        [
            InlineKeyboardButton(
                text="⬅️ Назад",
                callback_data="main_menu"
            )
        ]
    ]
)