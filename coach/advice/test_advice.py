"""Free tests for the tips: a pretend 105B, so no credits are spent."""
import json
import tempfile
import unittest
from decimal import Decimal
from pathlib import Path
from types import SimpleNamespace as Obj

from coach.advice.command import as_text
from coach.advice.write import advise, usable
from coach.shared.ledger import Ledger
from coach.shared.logs import LogStore
from coach.shared.sarvam import Tracker


class PretendSarvam:
    def __init__(self, *replies):
        self.chat, self.replies, self.asked = self, list(replies), []

    def completions_v2(self, **request):
        self.asked.append(request)
        reply = self.replies.pop(0)
        return Obj(choices=[Obj(message=Obj(content=reply if isinstance(reply, str) else json.dumps(reply)))],
                   usage=Obj(prompt_tokens=100, completion_tokens=10, prompt_tokens_details=None))


def words(*titles, text="It thinks a lot. Turn that off."):
    return {"tips": [{"title": t, "text": text} for t in titles]}


class AdviceTest(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.path = Path(folder.name) / "calls.db"
        self.store = LogStore(self.path)
        for _ in range(4):
            self.store.add_api(app="shop", status=200, reply=json.dumps({"content": "Hello"}), request=json.dumps(
                {"messages": [{"role": "user", "content": "my key is sk_abcdefgh12345"}]}))
        self.findings = [
            {"call": 1, "kind": "repeat", "saving": Decimal("0.01"), "sure": 1.0},
            {"call": 2, "kind": "thinking", "saving": Decimal("0.02"), "sure": 0.9},
            {"call": 3, "kind": "thinking", "saving": Decimal("0.03"), "sure": 0.9},
            {"call": 4, "kind": "wrong_tool", "saving": Decimal("0.001"), "sure": 0.9}]
        self.save()

    def save(self):
        self.store.save_waste("shop", self.findings, {"calls": 4, "checked": 4, "left": 0, "spent": 0.1})

    def advise(self, *replies, **more):
        self.sarvam = PretendSarvam(*replies)
        return advise("shop", self.store, Tracker(self.sarvam, Ledger(self.path)), **more)

    def test_code_picks_the_biggest_savings_and_does_the_sums(self):
        tips = self.advise(words("Think less", "Save answers"), count=2)
        self.assertEqual([(t["kind"], t["saving"], t["title"]) for t in tips],
                         [("thinking", 0.05, "Think less"), ("repeat", 0.01, "Save answers")])
        self.assertEqual(self.store.advice("shop")[0]["tips"], tips)
        sent = self.sarvam.asked[0]
        self.assertEqual((sent["model"], sent["reasoning_effort"]), ("sarvam-105b", "none"))
        self.assertNotIn("reasoning_effort", str(sent["messages"]))
        self.assertNotIn("sk_abcdefgh12345", str(sent))

    def test_bad_words_get_one_retry_then_the_standard_text(self):
        tips = self.advise(words("Save ₹5"), words("Think less"), count=1)
        self.assertEqual((tips[0]["title"], tips[0]["written_by"]), ("Think less", "105B"))
        tips = self.advise("not json", words("a", "b"), count=1)
        self.assertEqual((tips[0]["title"], tips[0]["written_by"]), ("Too much thinking", "code"))
        self.assertIn("standard text", as_text("shop", tips))

    def test_numbers_and_the_wrong_language_are_refused(self):
        def ok(text, language="English"):
            return usable({"title": text, "text": text}, language)
        self.assertTrue(ok("Use Sarvam 105B less"))
        self.assertTrue(ok("Sarvam Prism वापरा, ते स्वस्त आहे आणि सोपे आहे", "Marathi"))
        for text in ("Save 5 calls", "५ वेळा वापरा", "Save ten rupees", "Half the %", " "):
            self.assertFalse(ok(text), text)
        self.assertFalse(ok("Think less", "Hindi"))
        self.assertFalse(ok("कम सोचें", "English"))
        self.assertFalse(usable(None, "English"))

    def test_the_warning_stays_until_a_test_passes_fully(self):
        def warned():
            return self.advise(words("Think less"), count=1)[0]["try_first"]
        self.assertTrue(warned())
        self.store.save_waste_proof("shop", {"fix": "thinking", "tested": 3, "as_good": 2})
        self.assertTrue(warned())
        self.store.save_waste_proof("shop", {"fix": "thinking", "tested": 3, "as_good": 3})
        self.assertFalse(warned())

    def test_old_advice_is_removed_only_when_something_changed(self):
        self.advise(words("Think less"), count=1)
        self.save()  # the same findings again
        self.assertEqual(len(self.store.advice("shop")), 1)
        self.findings.pop()
        self.save()
        self.assertEqual(self.store.advice("shop"), [])

    def test_no_waste_costs_nothing(self):
        with self.assertRaisesRegex(ValueError, "Look for waste first"):
            advise("other", self.store, None)
        self.findings = []
        self.save()
        self.assertEqual(self.advise(), [])
        self.assertIn("nothing to change", as_text("shop", []))


if __name__ == "__main__":
    unittest.main()
