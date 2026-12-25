from aiogram.utils.keyboard import InlineKeyboardBuilder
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

owner_participates_keyboard = InlineKeyboardMarkup(
    inline_keyboard=[
        [
            InlineKeyboardButton(
                text="✅ Да, буду участвовать",
                callback_data="owner_participates:yes"
            )
        ],
        [
            InlineKeyboardButton(
                text="❌ Нет, только организую",
                callback_data="owner_participates:no"
            )
        ],
        [
            InlineKeyboardButton(
                text="⬅️ Отмена",
                callback_data="main_menu"
            )
        ]
    ]
)

def get_back_keyboard(target: str = "main_menu") -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text="⬅️ Назад",
                    callback_data=target
                )
            ]
        ]
    )

def get_games_keyboard(games: list) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()

    for game in games:
        builder.button(text=game["title"], callback_data=f"game:{game["id"]}")
    
    builder.button(text="В меню", callback_data="main_menu")

    builder.adjust(1)
    return builder.as_markup()
