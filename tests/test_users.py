"""Integration tests for user registration."""
from database import get_db
from users import register_user
from tests.base import DatabaseTestCase


class UserTests(DatabaseTestCase):
    async def asyncSetUp(self):
        await super().asyncSetUp()
        await register_user(123, "Alex", None)

    async def test_user_upsert_updates_existing_row(self):
        await register_user(123, "Alexander", "alex")
        async with get_db() as db:
            async with db.execute("SELECT nickname, username FROM users WHERE user_id = ?",
                                  (123,)) as cursor:
                row = await cursor.fetchone()
        self.assertEqual(dict(row), {"nickname": "Alexander", "username": "alex"})


    async def test_registration_persists_user(self):
        await register_user(456, "Anna", None)
        async with get_db() as db:
            async with db.execute("SELECT * FROM users WHERE user_id = ?", (456,)) as cursor:
                row = await cursor.fetchone()
        self.assertEqual(dict(row), {
            "user_id": 456, "nickname": "Anna", "username": None,
        })

    async def test_repeated_registration_does_not_duplicate_user(self):
        await register_user(123, "Alex", "alex")
        await register_user(123, "Alex", None)
        async with get_db() as db:
            async with db.execute("SELECT * FROM users WHERE user_id = ?", (123,)) as cursor:
                rows = await cursor.fetchall()
        self.assertEqual(len(rows), 1)
        self.assertIsNone(rows[0]["username"])
