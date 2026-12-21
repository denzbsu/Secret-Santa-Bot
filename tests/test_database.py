"""Integration tests for database-level constraints."""
import sqlite3

from database import get_db
from games import create_game
from users import register_user
from tests.base import DatabaseTestCase


class DatabaseTests(DatabaseTestCase):
    async def asyncSetUp(self):
        await super().asyncSetUp()
        await register_user(123, "Alex", None)

    async def test_foreign_keys_and_cascade(self):
        game = await create_game(123, "Family")
        async with get_db() as db:
            with self.assertRaises(sqlite3.IntegrityError):
                await db.execute("INSERT INTO participants VALUES (?, ?, NULL)",
                                 (game["id"], 99999))
            await db.rollback()
            await db.execute("DELETE FROM games WHERE game_id = ?", (game["id"],))
            await db.commit()
            async with db.execute("SELECT COUNT(*) FROM participants") as cursor:
                row = await cursor.fetchone()
                self.assertEqual(row[0], 0)


    async def test_foreign_keys_enabled_on_each_connection(self):
        for _ in range(2):
            async with get_db() as db:
                async with db.execute("PRAGMA foreign_keys") as cursor:
                    row = await cursor.fetchone()
                self.assertEqual(row[0], 1)

    async def test_invalid_game_status_rejected(self):
        game = await create_game(123, "Family")
        async with get_db() as db:
            with self.assertRaises(sqlite3.IntegrityError):
                await db.execute("UPDATE games SET status = ? WHERE game_id = ?",
                                 ("invalid", game["id"]))
            await db.rollback()

    async def test_duplicate_invite_code_rejected(self):
        game = await create_game(123, "Family")
        async with get_db() as db:
            with self.assertRaises(sqlite3.IntegrityError):
                await db.execute(
                    "INSERT INTO games (owner_id, title, invite_code) VALUES (?, ?, ?)",
                    (123, "Other", game["invite_code"]),
                )
            await db.rollback()

    async def test_duplicate_membership_rejected_at_database_level(self):
        game = await create_game(123, "Family")
        async with get_db() as db:
            with self.assertRaises(sqlite3.IntegrityError):
                await db.execute(
                    "INSERT INTO participants (game_id, user_id) VALUES (?, ?)",
                    (game["id"], 123),
                )
            await db.rollback()
