import asyncio

from aiogram import Router, F
from aiogram.filters import Command, CommandStart
from aiogram.types import Message

from keyboards import main_keyboard
from text import MAIN_MENU_TEXT


router = Router()

@router.message(CommandStart())
async def start_handler(message: Message):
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

@router.message(Command("games"))
async def games_handler(message: Message):
    await message.answer("У тебя нет активных игр.")

@router.message(Command("countdown"))
async def countdown_handler(message: Message):
    for i in range(5, 0, -1):
        await message.answer(str(i))
        await asyncio.sleep(1)
    await message.answer("Done!")

@router.message(F.text)
async def echo_handler(message: Message):
    await message.answer(message.text)