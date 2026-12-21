"""Integration tests for the game service."""
import asyncio
import sqlite3

import database
from database import get_db
from games import (
    create_game, get_game, add_participant, get_user_games, has_access,
)
from users import register_user
from tests.base import DatabaseTestCase


class GameTests(DatabaseTestCase):
    async def asyncSetUp(self):
        await super().asyncSetUp()
        for uid, name in [(123, "Alex"), (456, "Anna"), (789, "Max")]:
            await register_user(uid, name, None)

    async def test_creation_and_persistence(self):
        game = await create_game(123, "Family")
        self.assertEqual(await get_game(game["id"]), game)
        self.assertEqual(game["participants"], [123])
        self.assertEqual(game["status"], "open")
        self.assertTrue(game["invite_code"])
        await database.init_db()
        self.assertEqual(await get_game(game["id"]), game)

    async def test_nonparticipating_owner(self):
        game = await create_game(123, "Friends", False)
        self.assertEqual(game["participants"], [])
        self.assertEqual(await get_game(game["id"]), game)
        self.assertTrue(await has_access(game["id"], 123))
        self.assertEqual([g["id"] for g in await get_user_games(123)], [game["id"]])

    async def test_distinct_games(self):
        one = await create_game(123, "Same title")
        two = await create_game(123, "Same title")
        self.assertNotEqual(one["id"], two["id"])
        self.assertNotEqual(one["invite_code"], two["invite_code"])
        self.assertCountEqual([g["id"] for g in await get_user_games(123)], [one["id"], two["id"]])

    async def test_add_and_reject_duplicate(self):
        game = await create_game(123, "Family")
        gid = game["id"]
        self.assertTrue(await add_participant(gid, 456))
        self.assertFalse(await add_participant(gid, 456))
        self.assertCountEqual((await get_game(gid))["participants"], [123, 456])

    async def test_missing_game_and_user(self):
        game = await create_game(123, "Family")
        self.assertFalse(await add_participant(99999, 456))
        self.assertFalse(await add_participant(game["id"], 99999))
        self.assertIsNone(await get_game(99999))
        self.assertFalse(await has_access(99999, 123))

    async def test_closed_game(self):
        game = await create_game(123, "Family")
        async with get_db() as db:
            await db.execute("UPDATE games SET status = ? WHERE game_id = ?",
                             ("drawn", game["id"]))
            await db.commit()
        self.assertFalse(await add_participant(game["id"], 456))
        self.assertEqual((await get_game(game["id"]))["participants"], [123])

    async def test_game_lists_and_access(self):
        one = await create_game(123, "Family")
        two = await create_game(456, "Friends", False)
        three = await create_game(789, "Work")
        await add_participant(one["id"], 456)
        await add_participant(two["id"], 123)
        self.assertEqual([g["id"] for g in await get_user_games(123)],
                         [one["id"], two["id"]])
        self.assertEqual([g["id"] for g in await get_user_games(456)],
                         [one["id"], two["id"]])
        self.assertEqual([g["id"] for g in await get_user_games(789)], [three["id"]])
        self.assertEqual(await get_user_games(99999), [])
        self.assertTrue(await has_access(one["id"], 123))
        self.assertTrue(await has_access(one["id"], 456))
        self.assertFalse(await has_access(one["id"], 789))

    async def test_concurrent_duplicate_registration(self):
        game = await create_game(123, "Family")
        results = await asyncio.gather(*(
            add_participant(game["id"], 456) for _ in range(5)
        ))
        self.assertEqual(results.count(True), 1)
        self.assertEqual(results.count(False), 4)
        self.assertCountEqual((await get_game(game["id"]))["participants"], [123, 456])

    async def test_unknown_owner_rejected(self):
        with self.assertRaises(sqlite3.IntegrityError):
            await create_game(99999, "Invalid")
        async with get_db() as db:
            async with db.execute("SELECT COUNT(*) FROM games") as cursor:
                row = await cursor.fetchone()
        self.assertEqual(row[0], 0)

    async def test_create_rolls_back_on_participant_failure(self):
        async with get_db() as db:
            await db.executescript("""
                CREATE TRIGGER reject_participant
                BEFORE INSERT ON participants
                BEGIN SELECT RAISE(ABORT, 'test failure'); END;
            """)
        with self.assertRaises(sqlite3.IntegrityError):
            await create_game(123, "Should roll back")
        async with get_db() as db:
            async with db.execute("SELECT COUNT(*) FROM games") as cursor:
                row = await cursor.fetchone()
        self.assertEqual(row[0], 0)

    async def test_title_with_quotes(self):
        title = "Anna's \"Christmas\""
        game = await create_game(123, title)
        self.assertEqual((await get_game(game["id"]))["title"], title)

    async def test_owner_can_join_later(self):
        game = await create_game(123, "Anna's game", False)
        game_id = game["id"]
        
        self.assertTrue(await has_access(game_id, 123))
        self.assertFalse(123 in game["participants"])

        self.assertTrue(await add_participant(game_id, 123))

    async def test_user_without_games_has_no_access(self):
        game1 = await create_game(456, "Alex's")
        game2 = await create_game(789, "Max's")

        self.assertFalse(await has_access(game1["id"], 123))
        self.assertFalse(await has_access(game2["id"], 123))

    async def test_membership_is_independent(self):
        game1 = await create_game(456, "Alex's")
        game2 = await create_game(789, "Max's")

        self.assertTrue(await add_participant(game1["id"], 123))
        self.assertFalse(123 in game2["participants"])
