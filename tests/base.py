"""Shared database setup; never opens the application's real database."""
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

import database


class DatabaseTestCase(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)

        path_patch = patch.object(
            database, "DB_PATH", Path(temp.name) / "test.db"
        )
        path_patch.start()
        self.addCleanup(path_patch.stop)

        await database.init_db()
