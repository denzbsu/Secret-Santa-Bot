"""Unit tests: no database or Telegram connection."""
import unittest

from keyboards import main_keyboard, get_back_keyboard, get_games_keyboard


class KeyboardTests(unittest.TestCase):

    def test_back_keyboards_are_independent(self):
        self.assertEqual(get_back_keyboard("my_games").inline_keyboard[0][0].callback_data,
                         "my_games")
        self.assertEqual(get_back_keyboard().inline_keyboard[0][0].callback_data,
                         "main_menu")

    def test_empty_keyboard(self):
        keyboard = get_games_keyboard([])
        self.assertEqual(len(keyboard.inline_keyboard), 1)
        self.assertEqual(keyboard.inline_keyboard[0][0].callback_data, "main_menu")


    def test_main_menu_actions(self):
        buttons = [b.callback_data for row in main_keyboard.inline_keyboard for b in row]
        self.assertEqual(buttons, ["create_game", "my_games", "join_game"])

    def test_game_keyboard_uses_title_and_id(self):
        keyboard = get_games_keyboard([
            {"id": 10, "title": "Family"},
            {"id": 20, "title": "Family"},
        ])
        self.assertEqual(
            [row[0].callback_data for row in keyboard.inline_keyboard],
            ["game:10", "game:20", "main_menu"],
        )
        self.assertEqual([row[0].text for row in keyboard.inline_keyboard[:2]],
                         ["Family", "Family"])
        self.assertTrue(all(len(row) == 1 for row in keyboard.inline_keyboard))
