"""Free tests: they use a pretend Sarvam client, so no credits are spent."""
import tempfile
import unittest
from decimal import Decimal
from pathlib import Path
from types import SimpleNamespace as Obj

from coach.shared.ledger import Ledger
from coach.shared.prices import cost_in_rupees
from coach.spending.report import as_text, summarise
from coach.shared.sarvam import Tracker


class PretendClient:
    def __init__(self, usage=True):
        self.chat = self
        self.usage = Obj(prompt_tokens=1000, completion_tokens=200,
                         prompt_tokens_details=Obj(cached_tokens=0)) if usage else None

    def completions_v2(self, **request):
        return Obj(usage=self.usage)


class CoachTest(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.ledger = Ledger(Path(folder.name) / "calls.db")
        self.tracker = Tracker(PretendClient(), self.ledger)

    def ask(self, text, model="sarvam-105b", **more):
        self.tracker.chat(model=model, messages=[{"role": "user", "content": text}], **more)

    def summary(self):
        return summarise(self.ledger.calls())

    def test_price_sums(self):
        self.assertEqual(cost_in_rupees("sarvam-105b", 1_000_000, 0, 1_000_000), Decimal(35))
        self.assertEqual(cost_in_rupees("sarvam-105b", 1_000_000, 1_000_000, 0), Decimal("0.25"))
        self.assertIsNone(cost_in_rupees("mystery-model", 10, 0, 10))

    def test_call_is_recorded_with_cost(self):
        self.ask("hello", label="homework")
        call = self.ledger.calls()[0]
        self.assertEqual(call["cost"], Decimal("0.015"))
        self.assertEqual((call["label"], call["question"]), ("homework", "hello"))

    def test_only_later_identical_calls_are_repeats(self):
        for text in ("a", "a", "a", "b"):
            self.ask(text)
        summary = self.summary()
        self.assertEqual(summary["total"], Decimal("0.060"))
        self.assertEqual(summary["repeats"][0]["extra_calls"], 2)
        self.assertEqual(summary["repeat_cost"], Decimal("0.030"))

    def test_different_settings_or_model_are_not_repeats(self):
        self.ask("a", temperature=0)
        self.ask("a", temperature=1)
        self.ask("a", model="gemma4", temperature=0)
        self.assertEqual(self.summary()["repeats"], [])

    def test_unknown_prices_are_reported_not_hidden(self):
        self.ask("a", model="mystery-model")
        self.tracker.client = PretendClient(usage=False)
        self.ask("b")
        self.assertEqual(self.summary()["unknown"], 2)
        self.assertIn("unknown price", as_text(self.summary()))

    def test_empty_report_and_streaming(self):
        self.assertIn("Nothing recorded", as_text(self.summary()))
        with self.assertRaises(ValueError):
            self.ask("a", stream=True)


if __name__ == "__main__":
    unittest.main()
