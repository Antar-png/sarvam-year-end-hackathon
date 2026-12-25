"""Free tests for matching calls to tasks and for the web page's data."""
import json
import sqlite3
import tempfile
import unittest
from concurrent.futures import ThreadPoolExecutor
from decimal import Decimal
from pathlib import Path
from types import SimpleNamespace as Obj

from coach import data, tasks
from coach.ledger import Ledger
from coach.logs import LogStore
from coach.tracker import Tracker

CARD = {"type": "Study app", "about": "Helps students.",
        "tasks": [{"name": "make a quiz", "description": "Writes questions"},
                  {"name": "mark an answer", "description": "Checks work"}]}


class PretendPrism:
    """Says 'quiz' or 'mark' by looking at the text. Breaks on 'crash'."""
    def __init__(self):
        self.decisions, self.asked = self, 0

    def create(self, *, model, state, questions):
        self.asked += 1
        asked = json.loads(state)["ai_call"]["asked"]
        if "crash" in asked:
            raise RuntimeError("Prism is down")
        choice = "task_1" if "quiz" in asked else "task_2" if "mark" in asked else "other"
        sure = 0.4 if "maybe" in asked else 0.9
        return Obj(usage=Obj(input_tokens=1000), answers={
            "task": Obj(choice=choice, probabilities={choice: sure})})


class TasksTest(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.path = Path(folder.name) / "calls.db"
        self.store, self.ledger = LogStore(self.path), Ledger(self.path)
        self.prism = PretendPrism()
        self.tracker = Tracker(self.prism, self.ledger)

    def add(self, text, cost="0.01", time="2026-12-25T12:00:00.000+00:00", **more):
        self.store.add_api(**{"time": time, "app": "homework", "path": "/v2/chat/completions",
                              "status": 200, "model": "sarvam-105b", "cost": cost,
                              "reply": '{"content": "ok", "tool_calls": [{"id": "t1", "name": "save"}]}',
                              "request": json.dumps({"messages": [{"role": "user", "content": text}]}), **more})

    def match(self, **more):
        return tasks.match("homework", self.store, self.tracker, **more)

    def found(self):
        return [c["task"] for c in self.store.api()]

    def test_calls_are_matched_and_unsure_is_not_guessed(self):
        for text in ("a quiz", "mark this", "hello", "maybe quiz"):
            self.add(text)
        self.store.save_card("homework", CARD, {})
        self.match()
        self.assertEqual(self.found(), ["make a quiz", "mark an answer", "something else", "not sure"])
        self.assertEqual(self.ledger.calls()[0]["cost"], Decimal("0.004"))

    def test_same_request_is_asked_once_and_limit_works(self):
        for text in ("quiz", "quiz", "mark", "mark 2"):
            self.add(text)
        self.store.save_card("homework", CARD, {})
        self.assertEqual(self.match(limit=1), {"matched": 2, "asked": 1, "left": 2})
        self.assertEqual(self.match(), {"matched": 2, "asked": 2, "left": 0})
        self.match()
        self.assertEqual(self.prism.asked, 3)

    def test_good_answers_are_kept_when_one_fails(self):
        for text in ("quiz", "crash"):
            self.add(text)
        self.store.save_card("homework", CARD, {})
        with self.assertRaises(RuntimeError):
            self.match()
        self.assertEqual(self.found(), ["make a quiz", None])

    def test_card_is_needed_and_a_new_card_clears_old_matches(self):
        self.add("quiz")
        with self.assertRaisesRegex(ValueError, "no card yet"):
            self.match()
        self.store.save_card("homework", CARD, {})
        self.match()
        self.store.save_card("homework", CARD, {})
        self.assertEqual(self.found(), [None])

    def test_older_database_still_opens(self):
        self.add("quiz")
        with sqlite3.connect(self.path) as db:
            db.execute("ALTER TABLE api_log DROP COLUMN task")
        with ThreadPoolExecutor(8) as pool:  # several commands opening it together
            stores = list(pool.map(LogStore, [self.path] * 8))
        self.assertIsNone(stores[0].api()[0]["task"])

    def test_page_data_adds_up(self):
        self.add("quiz", cost="0.10")
        self.add("mark", cost="0.20", time="2026-12-25T19:00:00.000+00:00")  # 26 Dec in India
        self.add("speech", cost=None)
        self.add("bad", cost=None, status=500, problem="HTTP 500")
        self.store.add_product("homework", [{"time": "2026-12-25T12:00:01+00:00", "kind": "saved", "link": "t1"}])
        self.store.save_card("homework", CARD, {})
        self.match()
        page = data.build(self.store, self.ledger, demo=True)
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
        self.assertIsNone(data.build(self.store, self.ledger, "homework")["totals"]["coach_cost"])
        self.assertIsNotNone([r for r in page["timeline"] if r["source"] == "app"][0]["caused_by_call"])


if __name__ == "__main__":
    unittest.main()
