"""Two logs in the local database.

api_log:     what Sarvam was asked and what it replied. Same columns for every app.
product_log: what the app did. Every product is different, so only a few common
             fields are pulled out (all optional) and the original event is kept whole.
"""
import json
import os
import sqlite3
from contextlib import closing
from datetime import datetime, timezone
from decimal import Decimal
from pathlib import Path

from .ledger import DEFAULT_PATH
from .reading import NAMES, as_time, pick, question_of

API = ("time", "app", "path", "status", "problem", "model", "request_id", "session",
       "first_seconds", "total_seconds", "input_tokens", "cached_tokens", "output_tokens",
       "thinking_tokens", "cost", "client", "request", "reply", "task", "task_sure")
PRODUCT = ("time", "app", "kind", "session", "link", "summary", "event_id", "data")

class LogStore:
    def __init__(self, path=DEFAULT_PATH):
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with closing(sqlite3.connect(self.path)) as db, db:
            db.execute("BEGIN IMMEDIATE")  # if two commands start together, one waits
            db.execute(f"CREATE TABLE IF NOT EXISTS api_log (id INTEGER PRIMARY KEY, {', '.join(API)})")
            have = {column[1] for column in db.execute("PRAGMA table_info(api_log)")}
            for column in set(API) - have:  # logs made by an older version
                db.execute(f"ALTER TABLE api_log ADD COLUMN {column}")
            db.execute(f"CREATE TABLE IF NOT EXISTS product_log (id INTEGER PRIMARY KEY, "
                       f"{', '.join(PRODUCT)}, UNIQUE (app, event_id))")
            db.execute("CREATE TABLE IF NOT EXISTS app_card "
                       "(app TEXT PRIMARY KEY, studied TEXT, confirmed INTEGER, card TEXT, rules TEXT)")
        os.chmod(self.path, 0o600)  # full messages are inside: only this user may read it

    def add_api(self, **call):
        call["cost"] = None if call.get("cost") is None else str(call["cost"])
        with closing(sqlite3.connect(self.path)) as db, db:
            db.execute(f"INSERT INTO api_log ({', '.join(API)}) VALUES ({', '.join('?' * len(API))})",
                       [call.get(c) for c in API])

    def add_product(self, app, events):
        """Save any list of events. Collecting the same event again updates it, not doubles it."""
        saved = self.card(app)
        rules, rows = saved["rules"] if saved else {}, []
        for event in events:
            if not isinstance(event, dict):
                event = {"message": event}
            row = {"app": app, "data": json.dumps(event, ensure_ascii=False, default=str)}
            for field in NAMES:
                # A reader already uses our names, so the app's rules don't apply to it.
                row[field] = pick(event, field, {} if event.get("read_by") else rules)
            row["time"] = row["time"] or as_time(datetime.now(timezone.utc).isoformat())
            rows.append([row[c] for c in PRODUCT])
        with closing(sqlite3.connect(self.path)) as db, db:
            db.executemany(f"INSERT OR REPLACE INTO product_log ({', '.join(PRODUCT)}) "
                           f"VALUES ({', '.join('?' * len(PRODUCT))})", rows)
        return len(rows)

    def save_card(self, app, card, rules):
        """Save a new card, then read the app's saved events again with its new rules."""
        with closing(sqlite3.connect(self.path)) as db, db:
            db.execute("INSERT OR REPLACE INTO app_card VALUES (?, ?, 0, ?, ?)",
                       (app, datetime.now(timezone.utc).isoformat(timespec="seconds"),
                        json.dumps(card, ensure_ascii=False), json.dumps(rules)))
            # The new card may have different tasks, so calls must be matched again.
            db.execute("UPDATE api_log SET task = NULL, task_sure = NULL WHERE app = ?", (app,))
            for number, time, data in db.execute(
                    "SELECT id, time, data FROM product_log WHERE app = ?", (app,)).fetchall():
                event = json.loads(data)
                if not event.get("read_by"):
                    new = {f: pick(event, f, rules) for f in ("time", "kind", "session", "link", "summary")}
                    db.execute("UPDATE product_log SET time = ?, kind = ?, session = ?, link = ?, "
                               "summary = ? WHERE id = ?",
                               (new.pop("time") or time, *new.values(), number))

    def set_tasks(self, tasks):
        with closing(sqlite3.connect(self.path)) as db, db:
            db.executemany("UPDATE api_log SET task = ?, task_sure = ? WHERE id = ?",
                           [(task, sure, number) for number, (task, sure) in tasks.items()])

    def confirm_card(self, app):
        with closing(sqlite3.connect(self.path)) as db, db:
            db.execute("UPDATE app_card SET confirmed = 1 WHERE app = ?", (app,))

    def card(self, app):
        with closing(sqlite3.connect(self.path)) as db:
            row = db.execute("SELECT studied, confirmed, card, rules FROM app_card WHERE app = ?",
                             (app,)).fetchone()
        return row and {"studied": row[0], "confirmed": bool(row[1]),
                        "card": json.loads(row[2]), "rules": json.loads(row[3])}

    def _read(self, table, columns, app):
        with closing(sqlite3.connect(self.path)) as db:
            rows = db.execute(f"SELECT id, {', '.join(columns)} FROM {table} "
                              "WHERE ? IS NULL OR app = ? ORDER BY time, id", (app, app)).fetchall()
        return [dict(zip(("id", *columns), row)) for row in rows]

    def api(self, app=None):
        calls = self._read("api_log", API, app)
        for call in calls:
            call["cost"] = None if call["cost"] is None else Decimal(call["cost"])
            call["asked"] = question_of(call)
        return calls

    def product(self, app=None):
        return self._read("product_log", PRODUCT, app)
