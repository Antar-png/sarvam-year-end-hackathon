"""Free tests for the waste finder: pretend Prism and 105B, so no credits are spent."""
import json
import tempfile
import unittest
from decimal import Decimal
from pathlib import Path
from types import SimpleNamespace as Obj

from coach.shared.ledger import Ledger
from coach.shared.logs import LogStore
from coach.shared.prices import cost_in_rupees
from coach.shared.sarvam import Tracker
from coach.waste.command import as_text
from coach.waste.find import find
from coach.waste.prove import prove


def choice(name, sure=0.9):
    return Obj(type="choice", choice=name, probabilities={name: sure})


class PretendSarvam:
    """Judges by words in the request: easy, long, pick, reusable, unsure."""
    def __init__(self):
        self.decisions = self.chat = self
        self.asked, self.resent, self.better = [], [], "same"

    def create(self, *, model, state, questions):
        text, sure = json.loads(state)["request"], 0.9
        self.asked.append(list(questions))
        if "crash" in text:
            raise RuntimeError("Prism is down")
        if "unsure" in text:
            sure = 0.6
        answers = {"thinking": choice("none" if "easy" in text else "careful", sure),
                   "needed": choice("little" if "long" in text else "all", sure),
                   "pick": Obj(type="noul", noul=sure if "pick" in text else 0.1),
                   "reuse": Obj(type="noul", noul=0.95 if "reusable" in text else 0.8),
                   "better": choice(self.better)}
        return Obj(usage=Obj(input_tokens=400), answers={name: answers[name] for name in questions})

    def completions_v2(self, **request):
        self.resent.append(request)
        return Obj(choices=[Obj(message=Obj(content="new"))],
                   usage=Obj(prompt_tokens=1000, completion_tokens=10, prompt_tokens_details=None))


class WasteTest(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        path = Path(folder.name) / "calls.db"
        self.store, self.sarvam = LogStore(path), PretendSarvam()
        self.tracker = Tracker(self.sarvam, Ledger(path))

    def add(self, text, thinking=400, out=600, reply="ok", tools=None, model="sarvam-105b", **more):
        request = {"messages": [{"role": "user", "content": text}], "temperature": 0.2, "stream": True}
        if tools:
            request["tools"] = tools
        call = {"time": "2026-12-25T12:00:00+00:00", "app": "shop", "path": "/v2/chat/completions",
                "status": 200, "model": model, "input_tokens": 1000, "output_tokens": out,
                "thinking_tokens": thinking, "cost": cost_in_rupees(model, 1000, 0, out),
                "request": json.dumps(request), "reply": json.dumps({"content": reply}), **more}
        self.store.add_api(**call)

    def found(self):
        find("shop", self.store, self.tracker)
        return [(f["call"], f["kind"], f["saving"]) for f in self.store.waste("shop")[0]]

    def test_each_kind_and_its_sum(self):
        self.add("easy")         # 400 thinking tokens at 25 per million
        self.add("long")         # 200 answer tokens, three quarters not needed
        self.add("pick easy")    # 0.025 minus 1000 tokens on Prism at 4 per million
        self.add("hard")
        self.add("x", problem="hit the length limit before answering", reply="")
        self.assertEqual(self.found(), [
            (1, "thinking", Decimal("0.01")), (2, "too_long", Decimal("0.00375")),
            (3, "wrong_tool", Decimal("0.021")), (5, "no_answer", Decimal("0.025"))])

    def test_unsure_means_needed(self):
        for text in ("easy unsure", "long unsure", "pick unsure"):
            self.add(text)
        self.assertEqual(self.found(), [])

    def test_repeats_need_a_safe_and_good_first_answer(self):
        self.add("reusable", problem="hit the length limit before answering")
        for text in ("reusable", "reusable", "my balance", "my balance"):
            self.add(text)
        self.assertEqual([f[:2] for f in self.found()], [(1, "no_answer"), (3, "repeat")])

    def test_nothing_is_counted_twice(self):
        for _ in range(3):
            self.add("easy long pick reusable")
        self.add("easy long", thinking=590)
        spent = sum(c["cost"] for c in self.store.api())
        found = self.found()
        self.assertEqual([f[1] for f in found], ["wrong_tool", "repeat", "repeat", "thinking"])
        self.assertLess(sum(f[2] for f in found), spent)

    def test_cheap_unknown_and_tool_calls_are_left_alone(self):
        self.add("easy", out=10, input_tokens=10, cost=Decimal("0.0003"))
        self.add("easy", cost=None)
        self.add("easy tools", tools=[{"name": "write"}])
        self.add("easy other", model="glm5.3")  # thinking can't be switched off there
        self.assertEqual(self.found(), [])
        self.assertEqual(len(self.sarvam.asked), 1)

    def test_prism_is_paid_once_and_work_is_kept_after_a_failure(self):
        self.add("easy")
        self.add("crash")
        with self.assertRaises(RuntimeError):
            self.found()
        with self.assertRaises(RuntimeError):
            self.found()
        self.assertEqual(len(self.sarvam.asked), 3)

    def test_cost_counts_only_this_command(self):
        self.add("easy")
        self.found()
        self.tracker.ledger.add(
            label="money-coach", model="sarvam-prism", question="", fingerprint="", input_tokens=0,
            cached_tokens=0, output_tokens=0, cost=Decimal("5"))  # another command, same time
        self.assertEqual(sum(self.tracker.costs), Decimal("0.0016"))

    def test_proof_sends_the_same_request_with_thinking_off(self):
        self.add("easy")
        self.found()
        proof = prove("shop", self.store, self.tracker)
        sent = self.sarvam.resent[0]
        self.assertEqual((sent["reasoning_effort"], sent["temperature"]), ("none", 0.2))
        self.assertNotIn("stream", sent)
        self.assertEqual((proof["tested"], proof["as_good"]), (1, 1))
        self.assertEqual((proof["cost_before"], proof["cost_after"]), (0.025, 0.01025))
        self.sarvam.better = "b"  # the old answer is B in the first test
        self.assertEqual(prove("shop", self.store, self.tracker)["as_good"], 0)
        self.found()  # finding waste again keeps the proof
        self.assertIsNotNone(self.store.waste("shop")[1]["shop"]["proof"])

    def test_simple_errors_and_no_waste(self):
        with self.assertRaisesRegex(ValueError, "Nothing is recorded"):
            self.found()
        self.add("hard")
        self.assertEqual(self.found(), [])
        self.assertIn("No waste found", as_text("shop", *self.store.waste("shop")))
        with self.assertRaisesRegex(ValueError, "nothing to test"):
            prove("shop", self.store, self.tracker)


if __name__ == "__main__":
    unittest.main()
