from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from aiogram.fsm.context import FSMContext

from states import CreateGame
from games import create_game
from users import register_user
from keyboards import get_back_keyboard, owner_participates_keyboard
from texts import game_to_text


router = Router()

router.message.filter(F.chat.type == "private")
router.callback_query.filter(
    F.message.chat.type == "private"
)

@router.callback_query(F.data == "create_game")
async def create_game_callback(
    callback: CallbackQuery,
    state: FSMContext
):
    await callback.answer()

    await state.clear()
    await state.set_state(CreateGame.waiting_for_title)

    await callback.message.edit_text(
        "Введите название новой игры:",
        reply_markup=get_back_keyboard()
    )

@router.message(
    CreateGame.waiting_for_title,
    F.text,
    ~F.text.startswith("/")
)
async def receive_title(
    message: Message,
    state: FSMContext
):
    title = message.text.strip()

    if not title or len(title) > 60:
        await message.answer(
            "Название должно содержать от 1 до 60 символовr."
        )
        return

    await state.update_data(title=title)
    await state.set_state(CreateGame.waiting_for_participation)

    await message.answer(
        "Ты тоже будешь учавствовать в игре?",
        reply_markup=owner_participates_keyboard
    )

@router.callback_query(
    CreateGame.waiting_for_participation,
    F.data.in_({
        "owner_participates:yes",
        "owner_participates:no"
    })
)
async def receive_owner_participation(
    callback: CallbackQuery,
    state: FSMContext
):
    await callback.answer()

    data = await state.get_data()
    title = data["title"]

    owner_participates = callback.data == "owner_participates:yes"

    user = callback.from_user
    await register_user(
        user_id=user.id,
        nickname=user.first_name,
        username=user.username
    )

    game = await create_game(
        owner_id=user.id,
        title=title,
        owner_participates=owner_participates
    )

    await state.clear()

    await callback.message.answer(
        "Игра успешно создана!\n"+game_to_text(game),
        reply_markup=get_back_keyboard()
    )
    
