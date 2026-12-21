"""Command handlers with mocked Telegram message delivery."""
from types import SimpleNamespace
from unittest.mock import AsyncMock

from database import get_db
from handlers import commands
from keyboards import main_keyboard
from texts import MAIN_MENU_TEXT
from tests.base import DatabaseTestCase


class CommandTests(DatabaseTestCase):
    def message(self):
        return SimpleNamespace(
            from_user=SimpleNamespace(id=123, first_name="Alex", username="alex"),
            answer=AsyncMock(),
        )

    async def test_start_registers_user_and_shows_menu(self):
        message = self.message()
        await commands.start_handler(message)
        message.answer.assert_awaited_once_with(
            MAIN_MENU_TEXT, reply_markup=main_keyboard
        )
        async with get_db() as db:
            async with db.execute("SELECT * FROM users WHERE user_id = ?", (123,)) as cursor:
                row = await cursor.fetchone()
        self.assertEqual(dict(row), {
            "user_id": 123, "nickname": "Alex", "username": "alex",
        })

    async def test_id_returns_sender_id(self):
        message = self.message()
        await commands.id_handler(message)
        message.answer.assert_awaited_once_with("Твой Telegram ID: 123")

    async def test_help_sends_rules_placeholder(self):
        message = self.message()
        await commands.help_handler(message)
        message.answer.assert_awaited_once()
        self.assertIn("Правила", message.answer.call_args.args[0])
