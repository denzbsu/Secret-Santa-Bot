"""Unit tests for message formatting."""
import unittest

from texts import game_to_text


class TextTests(unittest.TestCase):
    def test_game_description_contains_title_id_and_code(self):
        game = {"title": 'Family "Christmas"', "id": 12, "invite_code": "AbC123"}
        self.assertEqual(
            game_to_text(game),
            'Игра "Family "Christmas""\nID: 12\nКод: AbC123',
        )
