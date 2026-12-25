"""Free tests for the app study: a pretend 105B answers, so no credits are spent."""
import json
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace as Obj

from coach.shared.logs import LogStore
from coach.study import study

ODD_LOG = [{"wkt": 1798199770 + i, "act": act, "who": {"visit": "v7"}, "res": f"result {i}",
            "password": "hunter2"} for i, act in enumerate(["quiz_made", "answer_marked", "quiz_made"])]
RULES = {"time": "wkt", "kind": "act", "session": "who.visit", "link": None, "summary": "res"}


class Pretend105B:
    def __init__(self, rules=RULES, **card):
        self.answer = {"app_type": "Study app", "about": "Helps students.", "unsure": [],
                       "tasks": [{"name": "make a quiz", "description": "Writes questions."}],
                       "log_rules": rules, **card}

    def chat(self, **request):
        self.request = request
        return Obj(choices=[Obj(message=Obj(content=json.dumps(self.answer)))])


class StudyTest(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.store = LogStore(Path(folder.name) / "calls.db")

    def add_call(self, app="homework", text="Make a quiz", key="sk_abcdefgh12345"):
        self.store.add_api(time="2026-12-25T12:00:00+00:00", app=app, path="/v2/chat/completions",
                           status=200, model="sarvam-105b", reply='{"content":"Q1"}',
                           request=json.dumps({"messages": [
                               {"role": "system", "content": "You are a tutor"},
                               {"role": "user", "content": f"{text} {key}"}]}))

    def test_rules_are_used_for_old_and_new_events(self):
        self.store.add_product("homework", ODD_LOG[:2])
        self.assertIsNone(self.store.product()[0]["kind"])
        study.study("homework", self.store, Pretend105B())
        self.store.add_product("homework", ODD_LOG[2:])
        events = self.store.product()
        self.assertEqual([e["kind"] for e in events], ["quiz_made", "answer_marked", "quiz_made"])
        self.assertEqual({e["session"] for e in events}, {"v7"})
        self.assertEqual([e["summary"] for e in events], ["result 0", "result 1", "result 2"])
        self.assertEqual(events[0]["time"][:16], "2026-12-25T11:56")

    def test_bad_rules_are_dropped(self):
        self.store.add_product("homework", ODD_LOG)
        saved = study.study("homework", self.store, Pretend105B(
            {"time": "act", "kind": "nothing", "link": "act", "session": "res"}))
        self.assertEqual(saved["rules"], {})
        self.assertIn("didn't work", study.as_text("homework", saved))

    def test_link_rule_must_match_a_real_call(self):
        self.store.add_api(time="2026-12-25T12:00:00+00:00", app="homework", status=200, request="{}",
                           reply="{}", request_id="call-123456")
        self.store.add_product("homework", [{"why": "call-123456"}])
        saved = study.study("homework", self.store, Pretend105B({"link": "why"}))
        self.assertEqual(saved["rules"], {"link": "why"})

    def test_105b_can_only_choose_real_fields_and_sees_no_secrets(self):
        self.add_call()
        self.store.add_product("homework", ODD_LOG)
        ai = Pretend105B()
        study.study("homework", self.store, ai)
        shape = ai.request["response_format"]["json_schema"]["schema"]
        self.assertEqual(shape["properties"]["log_rules"]["properties"]["time"]["enum"],
                         ["act", "password", "res", "who.visit", "wkt", None])
        sent = ai.request["messages"][1]["content"]
        self.assertIn("You are a tutor", sent)
        self.assertNotIn("hunter2", sent)
        self.assertNotIn("sk_abcdefgh", sent)

    def test_only_this_app_is_sent(self):
        self.add_call()
        self.add_call(app="diary", text="my private diary")
        ai = Pretend105B()
        study.study("homework", self.store, ai)
        self.assertNotIn("private diary", ai.request["messages"][1]["content"])

    def test_known_products_get_a_card_but_keep_their_reader(self):
        event = {"time": 1798199770, "kind": "tool", "summary": "write", "read_by": "opencode"}
        self.store.add_product("opencode", [event])
        saved = study.study("opencode", self.store, Pretend105B({"kind": "summary"}))
        self.assertEqual(saved["rules"], {})
        self.assertEqual(self.store.product()[0]["kind"], "tool")

    def test_confirm_and_study_again(self):
        self.add_call()
        study.study("homework", self.store, Pretend105B())
        self.store.confirm_card("homework")
        self.assertIn("confirmed by you", study.as_text("homework", self.store.card("homework")))
        ai = Pretend105B()
        study.study("homework", self.store, ai, note="It is for teachers")
        self.assertIn("It is for teachers", ai.request["messages"][1]["content"])
        self.assertFalse(self.store.card("homework")["confirmed"])

    def test_simple_errors_and_old_card_is_kept(self):
        with self.assertRaisesRegex(ValueError, "Nothing is recorded"):
            study.study("homework", self.store, Pretend105B())
        self.add_call()
        study.study("homework", self.store, Pretend105B())
        with self.assertRaisesRegex(ValueError, "complete answer"):
            study.study("homework", self.store, Pretend105B(app_type=""))
        tries = [Pretend105B(app_type="Homework"), Pretend105B()]
        study.study("homework", self.store, Obj(chat=lambda **r: tries.pop(0).chat(**r)))
        self.assertEqual(tries, [])
        self.assertEqual(self.store.card("homework")["card"]["type"], "Study app")


if __name__ == "__main__":
    unittest.main()
