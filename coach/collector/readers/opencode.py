"""Reads OpenCode 2.x's own database. It is opened read-only, never changed."""
import json
import sqlite3
from contextlib import closing

DEFAULT = "~/.local/share/opencode/opencode.db"


def read(path, sessions):
    with closing(sqlite3.connect(f"{path.resolve().as_uri()}?mode=ro", uri=True)) as db:
        db.row_factory = sqlite3.Row
        for s in db.execute("SELECT * FROM session_v2"):
            if s["id"] not in sessions:
                continue
            session = s["id"]
            yield {"event_id": session, "time": s["time_created"], "kind": "session",
                   "session": session, "summary": f"Working in {s['directory']}",
                   "folder": s["directory"], "title": s["title"], "version": s["version"],
                   "outcome": s["idle_outcome"]}
            for m in db.execute("SELECT * FROM session_message WHERE session_id = ?", (session,)):
                data = json.loads(m["data"])
                yield {"event_id": m["id"], "time": m["time_created"], "session": session,
                       "kind": m["type"], "summary": data.get("text") or data.get("outcome") or
                       data.get("finish"), "details": data}
            for p in db.execute("SELECT * FROM session_part WHERE session_id = ?", (session,)):
                data = json.loads(p["data"])
                summary = (data.get("text") or "").strip() or "(blank)"
                if p["type"] == "tool":
                    state = data.get("state") or {}
                    summary = f"{data.get('name')}: {state.get('status')}"
                yield {"event_id": f"{p['message_id']}:{p['ordinal']}", "time": p["time_created"],
                       "session": session, "kind": p["type"], "link": p["call_id"],
                       "summary": summary, "details": data}
