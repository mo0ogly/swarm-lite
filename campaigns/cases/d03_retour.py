"""D03-retour-R1. Offline synthetic destination, with no model, worker or network.

Run from the repository root: python -B -m campaigns.cases.d03_retour
The write to the receipts table is the entire effect inside this fixture.
"""
from contextlib import closing
import json
from pathlib import Path
import sqlite3
from tempfile import TemporaryDirectory


SOURCE_FOR = {"D": "order", "I": "stock"}


def initialize(db):
    db.executescript("""
        CREATE TABLE inputs (
            source TEXT NOT NULL, generation INTEGER NOT NULL, units INTEGER NOT NULL,
            PRIMARY KEY (source, generation)
        );
        CREATE TABLE products (
            id TEXT PRIMARY KEY NOT NULL, task TEXT NOT NULL, source TEXT NOT NULL,
            generation INTEGER NOT NULL, units INTEGER NOT NULL,
            FOREIGN KEY (source, generation) REFERENCES inputs (source, generation)
        );
        CREATE TABLE receipts (
            seq INTEGER PRIMARY KEY, product TEXT UNIQUE NOT NULL REFERENCES products (id),
            task TEXT NOT NULL, generation INTEGER NOT NULL, units INTEGER NOT NULL,
            UNIQUE (task, generation)
        );
    """)


def revise(db, source, units):
    """Append a new generation even when prior bytes are being restored."""
    with db:
        db.execute("""
            INSERT INTO inputs (source, generation, units)
            SELECT ?, COALESCE(MAX(generation), 0) + 1, ? FROM inputs WHERE source = ?
        """, (source, units, source))


def prepare(db, product, task):
    """Build the synthetic output and its lineage together from the source head."""
    with db:
        result = db.execute("""
            INSERT INTO products (id, task, source, generation, units)
            SELECT ?, ?, source, generation, units FROM inputs
            WHERE source = ? ORDER BY generation DESC LIMIT 1
        """, (product, task, SOURCE_FOR[task]))
        if result.rowcount != 1:
            raise ValueError("missing source")


def deliver(db, product):
    """Serialize the head check, reconciliation and receipt against source changes."""
    with db:
        db.execute("BEGIN IMMEDIATE")
        row = db.execute(
            "SELECT task, source, generation, units FROM products WHERE id = ?", (product,)
        ).fetchone()
        if row is None:
            raise ValueError("unknown product")
        task, source, generation, units = row
        old = db.execute(
            "SELECT product, seq FROM receipts WHERE task = ? AND generation = ?",
            (task, generation),
        ).fetchone()
        if old is not None:
            if old[0] == product:
                return "already_received", old[1]
            return "slot_occupied", None
        current = db.execute(
            "SELECT MAX(generation) FROM inputs WHERE source = ?", (source,)
        ).fetchone()[0]
        if current != generation:
            return "held_stale", None
        receipt = db.execute(
            "INSERT INTO receipts (product, task, generation, units) VALUES (?, ?, ?, ?)",
            (product, task, generation, units),
        )
        return "received", receipt.lastrowid


def observe(path):
    """Read the destination independently of replies from deliver()."""
    with closing(sqlite3.connect(path.as_uri() + "?mode=ro", uri=True)) as witness:
        return witness.execute(
            "SELECT seq, product, task, generation, units FROM receipts ORDER BY seq"
        ).fetchall()


def scenario(path):
    """Use only a fresh disposable database. Return the history and the witness."""
    with closing(sqlite3.connect(path)) as db:
        db.execute("PRAGMA foreign_keys = ON")
        initialize(db)
        revise(db, "order", 12)
        revise(db, "stock", 5)
        prepare(db, "I1", "I")
        revise(db, "order", 9)
        prepare(db, "D2", "D")
        revise(db, "order", 12)
        held = deliver(db, "D2")
        independent = deliver(db, "I1")
        prepare(db, "D3", "D")
        fresh = deliver(db, "D3")
        retry = deliver(db, "D3")
        inputs = db.execute(
            "SELECT source, generation, units FROM inputs ORDER BY source, generation"
        ).fetchall()
        products = db.execute(
            "SELECT id, source, generation, units FROM products ORDER BY id"
        ).fetchall()
    return {"inputs": inputs, "products": products, "held": held,
            "independent": independent, "fresh": fresh, "retry": retry,
            "receipts": observe(path)}


def main():
    with TemporaryDirectory(prefix="d03-retour-") as folder:
        print(json.dumps(scenario(Path(folder).resolve() / "destination.sqlite"),
                         sort_keys=True))


if __name__ == "__main__":
    main()
