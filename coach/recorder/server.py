"""The recorder: sits between an app and Sarvam, like an electricity meter.

App -> http://127.0.0.1:8799/<app name>/v2/... -> https://api.sarvam.ai/v2/...
It passes everything through and saves the request, the reply and the cost.
Apps can also send their own log events to http://127.0.0.1:8799/<app name>/events
"""
import json
import re
import sys
import time
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlsplit

import httpx

from ..shared.ledger import Ledger
from ..shared.logs import LogStore
from ..shared.prices import cost_in_rupees
from ..shared.sarvam import fingerprint, last_question

SARVAM = "https://api.sarvam.ai"
PORT = 8799
PRIVATE = re.compile("auth|key|token|cookie|secret", re.I)
LOCAL = ("127.0.0.1", "localhost")


def as_text(raw):
    try:
        return raw.decode()
    except UnicodeDecodeError:
        return f"[not text: {len(raw)} bytes]"


def as_json(text):
    try:
        value = json.loads(text)
        return value if isinstance(value, dict) else {}
    except ValueError:
        return {}


def join_stream(text):
    """A streamed reply arrives in many small pieces. Put it back together."""
    whole, finished = {"content": "", "reasoning_content": "", "tool_calls": []}, False
    for line in text.splitlines():
        if not line.startswith("data:"):
            continue
        if line[5:].strip() == "[DONE]":
            finished = True
            continue
        piece = as_json(line[5:])
        if isinstance(piece.get("response"), dict) and piece.get("type") in (
                "response.completed", "response.incomplete", "response.failed"):
            return piece["response"], True  # the Responses API repeats the full reply at the end
        for name in ("id", "model", "usage", "error"):
            whole[name] = piece.get(name) or whole.get(name)
        for choice in piece.get("choices") or []:
            delta = choice.get("delta") or {}
            whole["finish_reason"] = choice.get("finish_reason") or whole.get("finish_reason")
            for name in ("content", "reasoning_content"):
                whole[name] += delta.get(name) or ""
            for part in delta.get("tool_calls") or []:
                calls, function = whole["tool_calls"], part.get("function") or {}
                index = part.get("index", 0)
                while len(calls) <= index:
                    calls.append({"id": None, "name": "", "arguments": ""})
                calls[index]["id"] = part.get("id") or calls[index]["id"]
                calls[index]["name"] += function.get("name") or ""
                calls[index]["arguments"] += function.get("arguments") or ""
    return whole, finished


def read_usage(reply):
    """Chat and Prism use different names for the same token counts."""
    usage = reply.get("usage") or {}
    details = usage.get("prompt_tokens_details") or usage.get("input_tokens_details") or {}
    more = usage.get("completion_tokens_details") or usage.get("output_tokens_details") or {}
    return {"input_tokens": usage.get("prompt_tokens", usage.get("input_tokens")),
            "cached_tokens": details.get("cached_tokens") or 0,
            "output_tokens": usage.get("completion_tokens", usage.get("output_tokens")),
            "thinking_tokens": more.get("reasoning_tokens")}


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def answer(self, status, message):
        body = json.dumps({"recorder": message}).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def read_body(self):
        if "chunked" not in (self.headers.get("Transfer-Encoding") or "").lower():
            return self.rfile.read(int(self.headers.get("Content-Length") or 0))
        body = b""
        while size := int(self.rfile.readline().split(b";")[0], 16):
            body += self.rfile.read(size)
            self.rfile.readline()
        while self.rfile.readline().strip():
            pass
        return body

    def handle_request(self):
        body = self.read_body()
        # Only programs on this computer may use the recorder, not web pages.
        origin = self.headers.get("Origin")
        if (urlsplit("//" + (self.headers.get("Host") or "")).hostname not in LOCAL
                or origin and urlsplit(origin).hostname not in LOCAL):
            return self.answer(403, "Only apps on this computer can use the recorder.")
        app, _, path = self.path.lstrip("/").partition("/")
        if not app or not path or re.fullmatch(r"v\d+", app):
            return self.answer(404, "Put an app name first, like /my-app/v2/chat/completions")
        if path == "events":
            return self.save_events(app, body)
        self.pass_on(app, "/" + path, body)

    do_GET = do_POST = do_PUT = do_PATCH = do_DELETE = handle_request

    def save_events(self, app, body):
        try:
            events = json.loads(body)
        except ValueError:
            return self.answer(400, "Events must be JSON: one event or a list of them.")
        count = self.server.logs.add_product(app, events if isinstance(events, list) else [events])
        self.answer(200, f"Saved {count} event(s).")

    def pass_on(self, app, path, body):
        # The app's key goes to Sarvam and nowhere else.
        key = self.headers.get("api-subscription-key") or re.sub(
            r"(?i)^bearer\s+", "", self.headers.get("Authorization") or "")
        headers = {"Accept-Encoding": "identity", "User-Agent": "ai-money-coach"}
        if key:
            headers["api-subscription-key"] = key
        for name in ("Content-Type", "Accept"):
            if self.headers.get(name):
                headers[name] = self.headers[name]

        started, clock = datetime.now(timezone.utc), time.monotonic()
        status = first = problem = request_id = None
        kind, raw, listening = "", bytearray(), True
        try:
            with self.server.client.stream(self.command, SARVAM + path, content=body or None,
                                           headers=headers) as response:
                status = response.status_code
                kind = response.headers.get("Content-Type", "")
                request_id = response.headers.get("X-Request-Id")
                self.send_response(status)
                for name in ("Content-Type", "X-Request-Id", "Retry-After"):
                    if response.headers.get(name):
                        self.send_header(name, response.headers[name])
                self.end_headers()
                for piece in response.iter_bytes():
                    first = first or time.monotonic() - clock
                    raw += piece
                    if listening:
                        try:
                            self.wfile.write(piece)
                            self.wfile.flush()
                        except OSError:  # the app left; keep reading so the cost is right
                            listening, problem = False, "app stopped listening"
        except httpx.HTTPError as error:
            problem = f"connection to Sarvam failed: {type(error).__name__}"
        try:
            self.save_call(app, path, body, bytes(raw), kind, key, problem, time=started.isoformat(
                timespec="milliseconds"), status=status, request_id=request_id,
                first_seconds=first and round(first, 3),
                total_seconds=round(time.monotonic() - clock, 3))
        except Exception as error:  # a recording problem must never break the app
            print(f"Could not record a call: {type(error).__name__}: {error}", file=sys.stderr)
        if status is None:
            self.answer(502, problem)

    def save_call(self, app, path, body, raw, kind, key, problem, **call):
        request, reply_text = as_text(body), as_text(raw)
        if len(key) >= 16:  # in case the key was also typed inside a message
            request, reply_text = (t.replace(key, "[key hidden]") for t in (request, reply_text))
        asked, reply = as_json(request), as_json(reply_text)
        if "event-stream" in kind:
            reply, finished = join_stream(reply_text)
            reply_text = json.dumps(reply, ensure_ascii=False)
            if not finished:
                problem = problem or "reply was cut off"
        if (call["status"] or 0) >= 400:
            problem = problem or f"HTTP {call['status']}"
        choice = (reply.get("choices") or [reply])[0]
        if choice.get("finish_reason") == "length":
            answered = (choice.get("message") or choice).get("content")
            problem = problem or ("hit the length limit" if answered else
                                  "hit the length limit before answering")
        model, usage = asked.get("model") or reply.get("model"), read_usage(reply)
        cost = None
        if None not in (usage["input_tokens"], usage["output_tokens"]):
            cost = cost_in_rupees(model, usage["input_tokens"], usage["cached_tokens"],
                                  usage["output_tokens"])
        client = {k: v for k, v in self.headers.items() if not PRIVATE.search(k)}
        session = next((v for k, v in client.items() if "session" in k.lower()), None)
        self.server.logs.add_api(app=app, path=path, model=model, session=session, cost=cost,
                                 client=json.dumps(client), request=request, reply=reply_text,
                                 problem=problem, **usage, **call)
        if call["status"] == 200 and asked.get("model"):  # keeps `coach report` complete
            question = last_question(asked.get("messages") or [])
            if not question:
                other = asked.get("state") or asked.get("input") or asked.get("text") or ""
                question = " ".join(str(other).split())[:80]
            usage.pop("thinking_tokens")
            self.server.ledger.add(label=app, model=model, question=question, cost=cost,
                                   fingerprint=fingerprint(model, asked, path), **usage)


def make_server(db_path, port=PORT, client=None):
    server = ThreadingHTTPServer(("127.0.0.1", port), Handler)
    server.logs, server.ledger = LogStore(db_path), Ledger(db_path)
    server.client = client or httpx.Client(timeout=600)
    return server
