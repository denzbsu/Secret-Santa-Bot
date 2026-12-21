import aiosqlite
from pathlib import Path
from contextlib import asynccontextmanager


DB_PATH = Path(__file__).with_name("santa.db")

@asynccontextmanager
async def get_db():
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row

        await db.execute("PRAGMA foreign_keys = ON")

        yield db

async def init_db():
    async with get_db() as db:
        await db.executescript("""
           CREATE TABLE IF NOT EXISTS users (
                user_id INTEGER PRIMARY KEY,
                nickname TEXT NOT NULL,
                username TEXT
            );
            
            CREATE TABLE IF NOT EXISTS games (
                game_id INTEGER PRIMARY  KEY AUTOINCREMENT,
                owner_id INTEGER NOT NULL,
                title TEXT NOT NULL,
                invite_code TEXT UNIQUE NOT NULL,
                status TEXT NOT NULL DEFAULT 'open',

                CHECK (status IN ('open', 'drawn')),

                FOREIGN KEY (owner_id)
                    REFERENCES users(user_id)
            );

            CREATE TABLE IF NOT EXISTS participants (
                game_id INTEGER NOT NULL,
                user_id INTEGER NOT NULL,
                wishlist TEXT,

                PRIMARY KEY (game_id, user_id),

                FOREIGN KEY (game_id)
                    REFERENCES games(game_id)
                    ON DELETE CASCADE,

                FOREIGN KEY (user_id)
                    REFERENCES users(user_id)
            );
        """)

        await db.commit()

