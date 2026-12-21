import secrets
from database import get_db


async def get_game(game_id: int) -> dict | None:
    async with get_db() as db:
        async with db.execute("""
            SELECT
                game_id AS id,
                owner_id,
                title,
                invite_code,
                status
            FROM games
            WHERE game_id = ?
        """, (game_id,)) as cursor:
            row = await cursor.fetchone()

        if row is None:
            return None
        
        game = dict(row)

        async with db.execute("""
            SELECT user_id
            FROM participants
            WHERE game_id = ?
            ORDER BY user_id
        """, (game_id,)) as cursor:
            rows = await cursor.fetchall()

        game["participants"] = [
            row["user_id"] for row in rows
        ]

        return game

async def has_access(game_id: int, user_id: int) -> bool:
    async with get_db() as db:
        async with db.execute("""
            SELECT 1
            FROM games
            WHERE game_id = ?
                AND (
                    owner_id = ?
                    OR EXISTS (
                        SELECT 1
                        FROM participants
                        WHERE participants.game_id = games.game_id
                            AND participants.user_id = ?
                    )
                )
        """, (game_id, user_id, user_id)) as cursor:
            row = await cursor.fetchone()

        return row is not None

async def create_game(
    owner_id: int,
    title: str,
    owner_participates: bool = True
) -> dict:

    invite_code = secrets.token_urlsafe(8)

    async with get_db() as db:
        async with db.execute("""
            INSERT INTO games (
                owner_id,
                title,
                invite_code
            )
            VALUES (?, ?, ?)
        """, (owner_id, title, invite_code)) as cursor:
            game_id = cursor.lastrowid

        if owner_participates:
            await db.execute("""
                INSERT INTO participants (
                    game_id,
                    user_id
                )
                VALUES (?, ?)
            """, (game_id, owner_id))

        await db.commit()

    return {
        "id": game_id,
        "title": title,
        "owner_id": owner_id,
        "participants": [owner_id] if owner_participates else [],        
        "invite_code": invite_code,
        "status": "open"
    }

async def add_participant(game_id: int, user_id: int) -> bool:
    async with get_db() as db:
        async with db.execute("""
            INSERT INTO participants (game_id, user_id)
            SELECT g.game_id, u.user_id
            FROM games AS g
            JOIN users AS u ON u.user_id = ?
            WHERE g.game_id = ?
                AND g.status = 'open'

            ON CONFLICT (game_id, user_id) DO NOTHING
        """, (user_id, game_id)) as cursor:
            added = cursor.rowcount == 1

        await db.commit()

        return added

async def get_user_games(user_id: int) -> list[dict]:
    async with get_db() as db:
        async with db.execute("""
            SELECT game_id AS id, title, owner_id, status
            FROM games
            WHERE owner_id = ?
                OR game_id IN (
                    SELECT game_id
                    FROM participants
                    WHERE user_id = ?
                )
            ORDER BY game_id
        """, (user_id, user_id)) as cursor:
            rows = await cursor.fetchall()

        return [dict(row) for row in rows]
