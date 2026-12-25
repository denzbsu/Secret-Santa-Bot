from aiogram import Router, F
from aiogram.filters import Command, CommandStart
from aiogram.types import Message
from aiogram.fsm.context import FSMContext
from users import register_user
from keyboards import main_keyboard
from texts import MAIN_MENU_TEXT


router = Router()
router.message.filter(F.chat.type == "private")

@router.message(CommandStart())
async def start_handler(
    message: Message,
    state: FSMContext
):
    await state.clear()

    user = message.from_user

    await register_user(
        user_id=user.id,
        nickname=user.first_name,
        username=user.username
    )
    
    await message.answer(
        MAIN_MENU_TEXT,
        reply_markup=main_keyboard
    )

@router.message(Command("help"))
async def help_handler(message: Message):
    await message.answer("Правила Тайного Санты...")

@router.message(Command("id"))
async def id_handler(message: Message):
    await message.answer(f"Твой Telegram ID: {message.from_user.id}")
