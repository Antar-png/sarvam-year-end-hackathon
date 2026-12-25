"""Free tests for bringing in app logs."""
import sqlite3
import tempfile
import unittest
from pathlib import Path

from coach.collector import readers
from coach.shared.logs import LogStore


class CollectorTest(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.folder = Path(folder.name)
        self.logs = LogStore(self.folder / "calls.db")

    def test_any_log_file_can_be_collected_twice_without_doubles(self):
        file = self.folder / "app.log"
        file.write_text('{"level":"info","msg":"started"}\nnot json\n\n')
        for _ in range(2):
            self.logs.add_product("shop", readers.read(str(file)))
        self.assertEqual({e["summary"] for e in self.logs.product()}, {"started", "not json"})
        self.assertEqual(len(self.logs.product()), 2)

    def test_opencode_reader_skips_other_sessions(self):
        path = self.folder / "opencode.db"
        db = sqlite3.connect(path)
        db.executescript("""
            CREATE TABLE session_v2 (id, directory, title, version, idle_outcome, time_created);
            CREATE TABLE session_message (id, session_id, type, time_created, data);
            CREATE TABLE session_part (message_id, session_id, ordinal, type, call_id, time_created, data);
            INSERT INTO session_v2 VALUES ('s1','/work','t','2','succeeded',1798199770000),
                                          ('private','/home','t','2','succeeded',1798199770000);
            INSERT INTO session_message VALUES ('m1','s1','user',1798199770500,'{"text":"do it"}');
            INSERT INTO session_part VALUES ('m1','s1',0,'tool','call-1',1798199771000,
                '{"name":"write","state":{"status":"completed"}}');""")
        db.commit()
        db.close()
        self.logs.add_product("opencode", readers.read("opencode", path, {"s1"}))
        events = self.logs.product()
        self.assertEqual({e["session"] for e in events}, {"s1"})
        self.assertIn(("call-1", "write: completed"), [(e["link"], e["summary"]) for e in events])


if __name__ == "__main__":
    unittest.main()
