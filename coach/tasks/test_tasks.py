"""Free tests for matching calls to tasks."""
import json
import tempfile
import unittest
from decimal import Decimal
from pathlib import Path
from types import SimpleNamespace as Obj

from coach.shared.ledger import Ledger
from coach.shared.logs import LogStore
from coach.shared.sarvam import Tracker
from coach.tasks.match import match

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
        return match("homework", self.store, self.tracker, **more)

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


if __name__ == "__main__":
    unittest.main()
