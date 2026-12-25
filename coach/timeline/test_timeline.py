"""Free tests for the timeline."""
import tempfile
import unittest
from pathlib import Path

from coach.shared.logs import LogStore
from coach.timeline.show import as_text


class TimelineTest(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.folder = Path(folder.name)
        self.logs = LogStore(self.folder / "calls.db")

    def test_app_events_are_linked_to_the_call_that_caused_them(self):
        self.logs.add_api(time="2026-12-25T12:00:00.000+00:00", app="shop", status=200, request="{}",
                          model="sarvam-105b", reply='{"tool_calls": [{"id": "call-1", "name": "write"}]}')
        self.logs.add_product("shop", [
            {"time": "2026-12-25T12:00:01+00:00", "kind": "tool", "link": "call-1", "summary": "write: done"},
            {"time": "2026-12-25T12:00:02+00:00", "odd": [1, {"x": 2}]}])
        text = as_text(self.logs.api(), self.logs.product())
        self.assertIn("reply: use write", text)
        self.assertIn("write: done  (from API #1)", text)
        self.assertIn('"odd"', text)

    def test_empty(self):
        self.assertIn("Nothing recorded", as_text([], []))


if __name__ == "__main__":
    unittest.main()
