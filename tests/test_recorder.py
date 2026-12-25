"""Free tests for the recorder: a pretend Sarvam answers, so no credits are spent."""
import json
import sqlite3
import tempfile
import threading
import unittest
from decimal import Decimal
from pathlib import Path

import httpx

from coach import readers, timeline
from coach.recorder import make_server

KEY = "pretend-key-for-tests"
USAGE = {"prompt_tokens": 1000, "completion_tokens": 200,
         "prompt_tokens_details": {"cached_tokens": 0},
         "completion_tokens_details": {"reasoning_tokens": 50}}


def pieces(done=True):
    tool = {"index": 0, "id": "call-1", "function": {"name": "write", "arguments": '{"a"'}}
    rest = {"index": 0, "function": {"arguments": ":1}"}}
    for delta in ({"reasoning_content": "Hmm"}, {"content": "नम"}, {"content": "स्ते"},
                  {"tool_calls": [tool]}, {"tool_calls": [rest]}):
        yield f"data: {json.dumps({'choices': [{'delta': delta}]}, ensure_ascii=False)}\n\n".encode()
    if done:
        yield f"data: {json.dumps({'choices': [], 'usage': USAGE})}\n\ndata: [DONE]\n\n".encode()


def pretend_sarvam(request):
    if request.headers.get("api-subscription-key") != KEY:
        return httpx.Response(403, json={"error": {"code": "invalid_api_key_error"}})
    body = json.loads(request.content or b"{}")
    if request.url.path == "/v2/systemone":
        return httpx.Response(200, json={"answers": {"q": {"noul": 0.9}},
                                         "usage": {"input_tokens": 500, "output_tokens": 0}})
    if body.get("model") == "offline":
        raise httpx.ConnectError("down")
    if body.get("max_tokens") == 1:
        return httpx.Response(200, json={"usage": USAGE, "choices": [
            {"message": {"content": None}, "finish_reason": "length"}]})
    if body.get("stream"):
        return httpx.Response(200, headers={"Content-Type": "text/event-stream", "X-Request-Id": "r1"},
                              content=b"".join(pieces(body.get("cut") is None)))
    return httpx.Response(200, headers={"X-Request-Id": "r1"}, json={
        "choices": [{"message": {"content": "Hi"}}], "usage": USAGE})


class RecorderTest(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.folder = Path(folder.name)
        self.db = self.folder / "calls.db"
        fake = httpx.Client(transport=httpx.MockTransport(pretend_sarvam))
        self.server = make_server(self.db, 0, fake)
        self.logs = self.server.logs
        threading.Thread(target=self.server.serve_forever, daemon=True).start()
        self.addCleanup(self.server.server_close)
        self.addCleanup(self.server.shutdown)
        self.url = f"http://127.0.0.1:{self.server.server_port}"

    def send(self, path="/shop/v2/chat/completions", headers=None, **body):
        body = {"model": "sarvam-105b", "messages": [{"role": "user", "content": "hello"}], **body}
        return httpx.post(self.url + path, json=body, trust_env=False,
                          headers={"Authorization": f"Bearer {KEY}", **(headers or {})})

    def test_call_is_passed_on_and_saved_in_full(self):
        reply = self.send(headers={"x-session-id": "s1"})
        self.assertEqual(reply.json()["choices"][0]["message"]["content"], "Hi")
        call = self.logs.api("shop")[0]
        self.assertEqual((call["model"], call["request_id"], call["session"], call["status"]),
                         ("sarvam-105b", "r1", "s1", 200))
        self.assertEqual(call["cost"], Decimal("0.015"))
        self.assertIn("hello", call["request"])
        self.assertIn("Hi", call["reply"])
        self.assertEqual(self.server.ledger.calls()[0]["question"], "hello")

    def test_streamed_reply_reaches_app_unchanged_and_is_joined(self):
        self.assertEqual(self.send(stream=True).content, b"".join(pieces()))
        call = self.logs.api()[0]
        reply = json.loads(call["reply"])
        self.assertEqual((reply["content"], reply["reasoning_content"]), ("नमस्ते", "Hmm"))
        self.assertEqual(reply["tool_calls"], [{"id": "call-1", "name": "write", "arguments": '{"a":1}'}])
        self.assertEqual((call["cost"], call["thinking_tokens"], call["problem"]),
                         (Decimal("0.015"), 50, None))

    def test_cut_off_stream_is_marked(self):
        self.send(stream=True, cut=True)
        call = self.logs.api()[0]
        self.assertEqual((call["problem"], call["cost"]), ("reply was cut off", None))

    def test_paying_for_no_answer_is_marked(self):
        self.send(max_tokens=1)
        call = self.logs.api()[0]
        self.assertEqual(call["problem"], "hit the length limit before answering")
        self.assertEqual(call["cost"], Decimal("0.015"))

    def test_key_is_never_saved(self):
        self.send(messages=[{"role": "user", "content": f"my key is {KEY}"}])
        self.send(headers={"api-subscription-key": KEY})
        self.assertEqual(len(self.logs.api()), 2)
        self.assertNotIn(KEY.encode(), self.db.read_bytes())

    def test_prism_cost(self):
        self.send("/shop/v2/systemone", model="sarvam-prism", state="x")
        self.assertEqual(self.logs.api()[0]["cost"], Decimal("0.002"))

    def test_failures_are_recorded_but_not_counted_as_spending(self):
        self.assertEqual(self.send(headers={"Authorization": "Bearer wrong"}).status_code, 403)
        self.assertEqual(self.send(model="offline").status_code, 502)
        self.assertEqual([c["problem"] for c in self.logs.api()],
                         ["HTTP 403", "connection to Sarvam failed: ConnectError"])
        self.assertEqual(self.server.ledger.calls(), [])

    def test_web_pages_and_missing_app_name_are_refused(self):
        self.assertEqual(self.send(headers={"Origin": "https://bad.example"}).status_code, 403)
        self.assertEqual(self.send(headers={"Host": "bad.example"}).status_code, 403)
        self.assertEqual(self.send("/v2/chat/completions").status_code, 404)
        self.assertEqual(self.logs.api(), [])

    def test_any_shape_of_product_event_is_kept(self):
        events = [{"event": "email sent", "ts": 1798199770, "to": 3}, {"odd": [1, {"x": 2}]}, "plain text"]
        reply = httpx.post(self.url + "/shop/events", json=events, trust_env=False)
        self.assertEqual(reply.status_code, 200)
        saved = self.logs.product("shop")
        self.assertEqual(len(saved), 3)
        self.assertEqual((saved[0]["kind"], saved[0]["time"][:10]), ("email sent", "2026-12-25"))
        self.assertIn('"odd"', timeline.as_text([], saved))
        self.assertIn({"odd": [1, {"x": 2}]}, [json.loads(e["data"]) for e in saved])

    def test_any_log_file_can_be_collected_twice_without_doubles(self):
        file = self.folder / "app.log"
        file.write_text('{"level":"info","msg":"started"}\nnot json\n\n')
        for _ in range(2):
            self.logs.add_product("shop", readers.read(str(file)))
        self.assertEqual({e["summary"] for e in self.logs.product()}, {"started", "not json"})
        self.assertEqual(len(self.logs.product()), 2)

    def test_opencode_reader_links_to_the_call_and_skips_other_sessions(self):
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
        self.send("/opencode/v2/chat/completions", stream=True, headers={"x-session-id": "s1"})
        self.logs.add_product("opencode", readers.read("opencode", path, {"s1"}))
        self.assertEqual({e["session"] for e in self.logs.product()}, {"s1"})
        text = timeline.as_text(self.logs.api(), self.logs.product())
        self.assertIn("write: completed  (from API #1)", text)


if __name__ == "__main__":
    unittest.main()
