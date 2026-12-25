"""Free tests for the shared storage."""
import sqlite3
from contextlib import closing
import tempfile
import unittest
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from coach.shared.logs import LogStore


class SharedTest(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.folder = Path(folder.name)
        self.logs = LogStore(self.folder / "calls.db")

    def test_older_database_still_opens(self):
        self.logs.add_api(app="shop", request="{}", reply="{}")
        with closing(sqlite3.connect(self.logs.path)) as db, db:
            db.execute("ALTER TABLE api_log DROP COLUMN task")
        with ThreadPoolExecutor(8) as pool:  # several commands opening it together
            stores = list(pool.map(LogStore, [self.logs.path] * 8))
        self.assertIsNone(stores[0].api()[0]["task"])



if __name__ == "__main__":
    unittest.main()
