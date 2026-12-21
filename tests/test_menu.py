"""Call handlers directly with mocked Telegram I/O and real SQLite."""
from types import SimpleNamespace
from unittest.mock import AsyncMock

from database import get_db
from games import create_game, get_user_games, add_participant
from users import register_user
from handlers import menu
from keyboards import main_keyboard
from texts import MAIN_MENU_TEXT
from tests.base import DatabaseTestCase


class MenuTests(DatabaseTestCase):
    async def asyncSetUp(self):
        await super().asyncSetUp()
        await register_user(123, "Alex", None)
        self.game = await create_game(123, "Family")

    def callback(self, data, uid=123):
        return SimpleNamespace(
            data=data,
            from_user=SimpleNamespace(id=uid, first_name="Alex", username=None),
            answer=AsyncMock(),
            message=SimpleNamespace(edit_text=AsyncMock()),
        )

    async def test_open_owned_game_and_back(self):
        callback = self.callback(f"game:{self.game['id']}")
        await menu.game_page_callback(callback)
        callback.answer.assert_awaited_once_with()
        callback.message.edit_text.assert_awaited_once()
        keyboard = callback.message.edit_text.call_args.kwargs["reply_markup"]
        self.assertEqual(keyboard.inline_keyboard[0][0].callback_data, "my_games")

    async def test_denied_game(self):
        callback = self.callback(f"game:{self.game['id']}", 99999)
        await menu.game_page_callback(callback)
        callback.answer.assert_awaited_once()
        self.assertTrue(callback.answer.call_args.kwargs["show_alert"])
        callback.message.edit_text.assert_not_awaited()

    async def test_missing_game(self):
        callback = self.callback("game:99999")
        await menu.game_page_callback(callback)
        callback.answer.assert_awaited_once()
        self.assertTrue(callback.answer.call_args.kwargs["show_alert"])
        callback.message.edit_text.assert_not_awaited()

    async def test_malformed_game_id(self):
        callback = self.callback("game:bad")
        await menu.game_page_callback(callback)
        callback.answer.assert_awaited_once()
        self.assertTrue(callback.answer.call_args.kwargs["show_alert"])
        callback.message.edit_text.assert_not_awaited()

    async def test_create_callback_registers_new_user(self):
        callback = self.callback("create_game", 456)
        await menu.create_game_callback(callback)
        callback.answer.assert_awaited_once()
        callback.message.edit_text.assert_awaited_once()

    async def test_my_games_displays_titles(self):
        callback = self.callback("my_games")
        await menu.my_games_callback(callback)
        callback.answer.assert_awaited_once()
        keyboard = callback.message.edit_text.call_args.kwargs["reply_markup"]
        self.assertEqual(keyboard.inline_keyboard[0][0].text, "Family")
        self.assertEqual(keyboard.inline_keyboard[0][0].callback_data,
                         f"game:{self.game['id']}")


    async def test_create_callback_persists_game(self):
        callback = self.callback("create_game", 456)
        await menu.create_game_callback(callback)
        games = await get_user_games(456)
        self.assertEqual(len(games), 1)
        self.assertEqual(games[0]["owner_id"], 456)

    async def test_participant_can_open_game(self):
        await register_user(456, "Anna", None)
        self.assertTrue(await add_participant(self.game["id"], 456))
        callback = self.callback(f"game:{self.game['id']}", 456)
        await menu.game_page_callback(callback)
        callback.answer.assert_awaited_once_with()
        callback.message.edit_text.assert_awaited_once()
        self.assertIn("Family", callback.message.edit_text.call_args.args[0])

    async def test_empty_game_list(self):
        callback = self.callback("my_games", 456)
        await menu.my_games_callback(callback)
        callback.answer.assert_awaited_once_with()
        text = callback.message.edit_text.call_args.args[0]
        self.assertIn("нет активных игр", text)
        keyboard = callback.message.edit_text.call_args.kwargs["reply_markup"]
        self.assertEqual(len(keyboard.inline_keyboard), 1)
        self.assertEqual(keyboard.inline_keyboard[0][0].callback_data, "main_menu")

    async def test_back_to_main_menu(self):
        callback = self.callback("main_menu")
        await menu.main_menu_callback(callback)
        callback.answer.assert_awaited_once_with()
        callback.message.edit_text.assert_awaited_once_with(
            MAIN_MENU_TEXT, reply_markup=main_keyboard
        )

    async def test_join_placeholder_registers_user(self):
        # Actual invite-based joining is not implemented yet.
        callback = self.callback("join_game", 456)
        await menu.join_game_callback(callback)
        callback.answer.assert_awaited_once_with()
        callback.message.edit_text.assert_awaited_once()
        async with get_db() as db:
            async with db.execute("SELECT user_id FROM users WHERE user_id = ?", (456,)) as cursor:
                row = await cursor.fetchone()
        self.assertEqual(row["user_id"], 456)
        self.assertEqual(await get_user_games(456), [])
