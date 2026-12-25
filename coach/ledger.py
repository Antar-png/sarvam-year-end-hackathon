"""The spending record: one row per AI call, kept in a small local database."""
import sqlite3
from contextlib import closing
from datetime import datetime, timezone
from decimal import Decimal
from pathlib import Path

DEFAULT_PATH = Path(__file__).resolve().parent.parent / "data" / "calls.db"

COLUMNS = ("time", "label", "model", "question", "fingerprint",
           "input_tokens", "cached_tokens", "output_tokens", "cost")


class Ledger:
    def __init__(self, path=DEFAULT_PATH):
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with closing(sqlite3.connect(self.path)) as db, db:
            db.execute(
                "CREATE TABLE IF NOT EXISTS calls (id INTEGER PRIMARY KEY, "
                "time TEXT, label TEXT, model TEXT, question TEXT, fingerprint TEXT, "
                "input_tokens INTEGER, cached_tokens INTEGER, output_tokens INTEGER, "
                "cost TEXT)"  # text keeps the exact value; empty means unknown
            )

    def add(self, *, cost, **call):
        row = {"time": datetime.now(timezone.utc).isoformat(), **call,
               "cost": None if cost is None else str(cost)}
        with closing(sqlite3.connect(self.path)) as db, db:
            db.execute(
                f"INSERT INTO calls ({', '.join(COLUMNS)}) "
                f"VALUES ({', '.join('?' * len(COLUMNS))})",
                [row[c] for c in COLUMNS],
            )

    def calls(self):
        """Every recorded call, oldest first."""
        with closing(sqlite3.connect(self.path)) as db:
            rows = db.execute(f"SELECT {', '.join(COLUMNS)} FROM calls ORDER BY id").fetchall()
        calls = [dict(zip(COLUMNS, row)) for row in rows]
        for call in calls:
            call["cost"] = None if call["cost"] is None else Decimal(call["cost"])
        return calls
