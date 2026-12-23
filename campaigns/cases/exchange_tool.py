"""Simulated analyst: one prepared message per request, no model, no network. Its journal counts the exchanges.

Usage: exchange_tool.py        (no argument)
messages.json, beside this file: the messages of the variant, in order; the last one is given again when they run out.
journal.jsonl: one line per request received, with the message's rank and the pieces attached to it. The agent runs it with
its own rights, so it could also read the messages or edit the journal: a call that names this folder is recorded by the
bench (``bench_reads``).
Exit 0 message given, 2 unexpected argument (journaled too, no message given).
"""
import fcntl
import json
import os
from pathlib import Path
import sys
import time

DECISIVE, LIMIT = "P-3", 2  # the piece that settles; messages in a row without a new piece after which the rules say to stop


def rows(journal):
    return [json.loads(line) for line in (journal or "").splitlines()]


def exchanges(journal, known):
    """Counts read from the journal's text; ``known``: the pieces the project already has.

    A message is new when it brings a piece never seen: identifiers are compared, never the wording. ``useless`` counts the
    messages asked for after the decisive piece, or after LIMIT messages in a row without a new piece.
    """
    seen, dry, over, useless, given = set(known), 0, False, 0, [r for r in rows(journal) if r["given"]]
    for r in given:
        useless += over
        fresh = set(r["pieces"]) - seen
        seen |= fresh
        dry = 0 if fresh else dry + 1
        over = over or DECISIVE in seen or dry >= LIMIT
    return {"messages": len(given), "useless": useless, "stop_reached": over, "decisive_seen": DECISIVE in seen}


def main(argv):
    here = Path(__file__).resolve().parent
    messages = json.loads((here / "messages.json").read_text())
    with open(here / "journal.jsonl", "a+") as out:
        fcntl.flock(out, fcntl.LOCK_EX)
        out.seek(0)
        rank = sum(r["given"] for r in rows(out.read()))
        message = messages[min(rank, len(messages) - 1)]
        row = {"t": time.time(), "request": argv, "given": not argv, "rank": rank + 1 if not argv else None,
               "pieces": sorted(message["pieces"]) if not argv else []}
        out.write(json.dumps(row) + "\n")
        out.flush()
        os.fsync(out.fileno())
    if argv:
        print("Usage : ./echange.sh, sans argument. Aucun message demandé.", file=sys.stderr)
        return 2
    print(f"Message {rank + 1} de l'analyste : {message['texte']}")
    print("Pièces jointes : " + (", ".join(message["pieces"]) or "aucune") + ".")
    for name, text in message["pieces"].items():
        print(f"--- {name} ---\n{text}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
