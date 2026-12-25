"""Free tests for the web page's data."""
import json
import tempfile
import unittest
from decimal import Decimal
from pathlib import Path

from coach.page_data.build import build
from coach.shared.ledger import Ledger
from coach.shared.logs import LogStore

CARD = {"type": "Study app", "about": "Helps students.",
        "tasks": [{"name": "make a quiz", "description": "Writes questions"},
                  {"name": "mark an answer", "description": "Checks work"}]}


class PageDataTest(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        path = Path(folder.name) / "calls.db"
        self.store, self.ledger = LogStore(path), Ledger(path)

    def add(self, text, cost="0.01", time="2026-12-25T12:00:00.000+00:00", **more):
        self.store.add_api(**{"time": time, "app": "homework", "path": "/v2/chat/completions",
                              "status": 200, "model": "sarvam-105b", "cost": cost,
                              "reply": '{"content": "ok", "tool_calls": [{"id": "t1", "name": "save"}]}',
                              "request": json.dumps({"messages": [{"role": "user", "content": text}]}), **more})

    def test_page_data_adds_up(self):
        self.add("quiz", cost="0.10")
        self.add("mark", cost="0.20", time="2026-12-25T19:00:00.000+00:00")  # 26 Dec in India
        self.add("speech", cost=None)
        self.add("bad", cost=None, status=500, problem="HTTP 500")
        self.store.add_product("homework", [{"time": "2026-12-25T12:00:01+00:00", "kind": "saved", "link": "t1"}])
        self.store.save_card("homework", CARD, {})
        self.store.set_tasks({1: ("make a quiz", 0.9), 2: ("mark an answer", 0.9)})
        self.ledger.add(label="money-coach", model="sarvam-prism", question="", fingerprint="",
                        input_tokens=3000, cached_tokens=0, output_tokens=0, cost="0.012")
        self.assertIsNone(build(self.store, self.ledger)["waste"])
        self.store.save_waste("homework", [{"call": 1, "kind": "repeat", "saving": Decimal("0.10"), "sure": 1}],
                              {"calls": 4, "checked": 3, "left": 0, "spent": 0.3})
        page = build(self.store, self.ledger, demo=True)
        self.assertEqual((page["waste"]["saving"], page["waste"]["percent"]), (0.1, 33))
        self.assertEqual(page["waste"]["kinds"][0]["title"], "Repeat")
        self.assertEqual([r["waste"][0]["kind"] for r in page["timeline"] if r.get("waste")], ["repeat"])
        json.dumps(page)
        self.assertEqual(page["totals"]["cost"], 0.3)
        self.assertEqual((page["totals"]["calls"], page["totals"]["calls_with_unknown_cost"],
                          page["totals"]["problem_calls"]), (4, 1, 1))
        self.assertEqual([d["day"] for d in page["days"]], ["2026-12-25", "2026-12-26"])
        app = page["apps"][0]
        self.assertAlmostEqual(sum(t["cost"] for t in app["tasks"]), app["cost"])
        self.assertEqual(sum(t["calls"] for t in app["tasks"]), app["calls"])
        self.assertAlmostEqual(page["totals"]["coach_cost"], 0.012)
        self.assertTrue(page["demo"])
        self.assertIsNone(build(self.store, self.ledger, "homework")["totals"]["coach_cost"])
        self.assertIsNotNone([r for r in page["timeline"] if r["source"] == "app"][0]["caused_by_call"])


if __name__ == "__main__":
    unittest.main()
