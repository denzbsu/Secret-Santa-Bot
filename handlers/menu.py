from aiogram import Router, F
from aiogram.types import CallbackQuery

from keyboards import main_keyboard, get_back_keyboard, get_games_keyboard
from texts import MAIN_MENU_TEXT, game_to_text
from games import create_game, get_user_games, get_game, has_access
from users import register_user


router = Router()
router.callback_query.filter(
    F.message.chat_type == "private"
)

@router.callback_query(F.data == "create_game")
async def create_game_callback(callback: CallbackQuery):
    await callback.answer()

    user = callback.from_user
    await register_user(
        user_id=user.id,
        nickname=user.first_name,
        username=user.username
    )

    game = await create_game(
        owner_id=callback.from_user.id,
        title="Тестовая игра"
    )

    await callback.message.edit_text(
        "Игра успешно создана!\n" + game_to_text(game),
        reply_markup=get_back_keyboard()
    )

@router.callback_query(F.data == "my_games")
async def my_games_callback(callback: CallbackQuery):
    await callback.answer()
    
    user_games = await get_user_games(callback.from_user.id)
    games_keyboard = get_games_keyboard(user_games)
    
    message_text = "Твои игры" if user_games else "У тебя пока нет активных игр."
    
    await callback.message.edit_text(
        message_text,
        reply_markup=games_keyboard
    )

@router.callback_query(F.data == "join_game")
async def join_game_callback(callback: CallbackQuery):
    await callback.answer()

    user = callback.from_user
    await register_user(
        user_id=user.id,
        nickname=user.first_name,
        username=user.username
    )

    await callback.message.edit_text(
        "Присоединяйся че",
        reply_markup=get_back_keyboard()
    )

@router.callback_query(F.data.startswith("game:"))
async def game_page_callback(callback: CallbackQuery):
    try:
        game_id = int(callback.data.split(":")[1])
    except ValueError:
        await callback.answer(
            "Неккоректный ID игры!",
            show_alert=True
        )
        return

    user_id = callback.from_user.id
    game = await get_game(game_id)

    if not await has_access(game_id, user_id):
        await callback.answer(
            "Игра не найдена!",
            show_alert=True
        )
        return

    await callback.answer()

    await callback.message.edit_text(
        game_to_text(game),
        reply_markup=get_back_keyboard("my_games")
    )


@router.callback_query(F.data == "main_menu")
async def main_menu_callback(callback: CallbackQuery):
    await callback.answer()
    
    await callback.message.edit_text(
        MAIN_MENU_TEXT,
        reply_markup=main_keyboard
    )
