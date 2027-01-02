"""Adapter for the RED_01 synthetic receiver and the existing Lite R2 entry point.

Only for already-admitted fixture operations. The caller has to supply the
authoritative database, kept intact across restarts. No external effect or signer.
"""
import sqlite3
from contextlib import closing
from pathlib import Path

from swarm_lite.recovery import reconcile


class Receiver:
    def __init__(self, path):
        self.uri = Path(path).resolve().as_uri() + "?mode=rw"

    def connect(self):
        # A missing receiver must never be replaced by an empty ledger.
        return sqlite3.connect(self.uri, uri=True, timeout=5)

    def close_original(self, intent, terms):
        with closing(self.connect()) as db, db:
            db.execute("INSERT INTO close_original VALUES (?, ?)", (intent, terms))

    def deliver(self, intent, terms, generation):
        with closing(self.connect()) as db, db:
            db.execute("INSERT INTO delivery VALUES (?, ?, ?)", (intent, terms, generation))

    def lookup_closed(self, intent, terms):
        with closing(self.connect()) as db:
            row = db.execute(
                "SELECT o.generation, e.receipt FROM operation AS o "
                "LEFT JOIN effect AS e USING (intent) WHERE o.intent = ? AND o.terms = ?",
                (intent, terms),
            ).fetchone()
        if row is None or row[0] != 2:
            return None
        return [] if row[1] is None else [row[1]]

    def resume(self, intent, terms, record):
        self.close_original(intent, terms)
        return reconcile(
            intent, lambda key: self.lookup_closed(key, terms),
            lambda key: self.deliver(key, terms, 2), record,
        )
