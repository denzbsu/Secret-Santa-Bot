from aiogram import Router, F
from aiogram.types import CallbackQuery

from keyboards import main_keyboard, back_keyboard
from text import MAIN_MENU_TEXT


router = Router()

@router.callback_query(F.data == "create_game")
async def create_game_callback(callback: CallbackQuery):
    await callback.answer()

    await callback.message.edit_text(
        "Создавай че",
        reply_markup=back_keyboard
    )

@router.callback_query(F.data == "my_games")
async def my_games_callback(callback: CallbackQuery):
    await callback.answer()

    await callback.message.edit_text(
        "Твои игры че",
        reply_markup=back_keyboard
    )

@router.callback_query(F.data == "join_game")
async def join_game_callback(callback: CallbackQuery):
    await callback.answer()

    await callback.message.edit_text(
        "Присоединяйся че",
        reply_markup=back_keyboard
    )

@router.callback_query(F.data == "main_menu")
async def main_menu_callback(callback: CallbackQuery):
    await callback.answer()
    
    await callback.message.edit_text(
        MAIN_MENU_TEXT,
        reply_markup=main_keyboard
    )