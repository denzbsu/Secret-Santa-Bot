from database import get_db

async def register_user(
    user_id: int,
    nickname: str,
    username: str | None
) -> None:
    async with get_db() as db:
        await db.execute("""
            INSERT INTO users (
                user_id,
                nickname,
                username
            )
            VALUES (?, ?, ?)

            ON CONFLICT(user_id) DO UPDATE SET
                nickname = excluded.nickname,
                username = excluded.username
        """, (user_id, nickname, username))

        await db.commit()
