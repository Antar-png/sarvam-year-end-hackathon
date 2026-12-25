"""Helpers for reading saved calls and events. No database and no AI in here."""
import json
import re
from datetime import datetime, timezone

# Different products use different names for the same thing. First match wins.
NAMES = {
    "time": ("time", "timestamp", "created_at", "ts", "date"),
    "kind": ("kind", "type", "event", "level"),
    "session": ("session", "session_id", "sessionID", "sessionId", "conversation_id"),
    "link": ("link", "tool_call_id", "call_id", "request_id"),
    "summary": ("summary", "message", "msg", "text"),
    "event_id": ("event_id", "id", "uuid"),
}
SECRET_NAME = re.compile("password|passwd|secret|api_?key|authorization|cookie|token$", re.I)
SECRET_TEXT = re.compile(r"(?i)\b(sk[-_][\w-]{8,}|bearer\s+\S{8,})")


def dig(event, path):
    """Find a field, also inside other fields: `user.name` means name inside user."""
    if path in event:
        return event[path]
    for name in path.split("."):
        event = event.get(name) if isinstance(event, dict) else None
    return event


def pick(event, field, rules):
    """Use the app's own rule first, then the common names."""
    for path in (rules.get(field), *NAMES[field]):
        value = dig(event, path) if path else None
        if value not in (None, "") and (field != "time" or as_time(value)):
            if field == "time":
                return as_time(value)
            return value if isinstance(value, str) else json.dumps(value, ensure_ascii=False, default=str)
    return None


def as_time(value):
    """Turn a product's time (text, seconds or milliseconds) into one UTC format."""
    try:
        if isinstance(value, (int, float)):
            moment = datetime.fromtimestamp(value / 1000 if value > 1e11 else value, timezone.utc)
        else:
            moment = datetime.fromisoformat(value)
        return moment.astimezone(timezone.utc).isoformat(timespec="milliseconds")
    except (TypeError, ValueError, OverflowError, OSError):
        return None


def load(text):
    """Read saved JSON. Anything else gives an empty dictionary."""
    try:
        value = json.loads(text)
        return value if isinstance(value, dict) else {}
    except (TypeError, ValueError):
        return {}


def question_of(call):
    """The newest thing the app asked for in this call, as text."""
    request = load(call["request"])
    messages = [m for m in request.get("messages") or [] if isinstance(m, dict)]
    asked = next((m.get("content") for m in reversed(messages) if m.get("role") == "user"), None)
    for name in ("state", "input", "text"):
        asked = asked or request.get(name)
    return asked if isinstance(asked, str) else json.dumps(asked, ensure_ascii=False) if asked else ""


def answer_of(call):
    """Sarvam's reply as plain text, and any tools it told the app to use."""
    reply = load(call["reply"])
    message = ((reply.get("choices") or [{}])[0].get("message")) or reply
    tools = [{"id": t.get("id"), "name": t.get("name") or (t.get("function") or {}).get("name")}
             for t in message.get("tool_calls") or []]
    text = message.get("content")
    if not isinstance(text, str):
        text = json.dumps(reply["answers"], ensure_ascii=False) if reply.get("answers") else (
            reply.get("translated_text") or reply.get("transcript") or "")
    return {"text": text.strip(), "tools": tools}


def shrink(value, size):
    """Shorten long text and hide likely secrets before anything is sent to 105B."""
    if isinstance(value, dict):
        return {k: "[hidden]" if SECRET_NAME.search(k) and isinstance(v, str) else shrink(v, size)
                for k, v in list(value.items())[:30]}
    if isinstance(value, list):
        return [shrink(v, size) for v in value[:5]]
    if isinstance(value, str):
        value = SECRET_TEXT.sub("[hidden]", value)
        return value if len(value) <= size else value[:size] + "…"
    return value


def describe(call):
    """A short, safe summary of one call: what was asked and what came back."""
    request, answer = load(call["request"]), answer_of(call)
    system = next((m.get("content") for m in request.get("messages") or []
                   if isinstance(m, dict) and m.get("role") == "system"), None)
    if isinstance(request.get("questions"), dict):  # Prism: the questions are the instructions
        system = json.dumps(request["questions"], ensure_ascii=False)
    return {"model": call["model"], "path": call["path"],
            "instructions": shrink(system, 1500) if system else None,
            "asked": shrink(call["asked"], 400), "reply": shrink(answer["text"], 400),
            "tools_used": [t["name"] for t in answer["tools"]]}
