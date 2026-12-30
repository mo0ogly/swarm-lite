"""One send of an external operation, through a command that asks the recipient first. Opt-in: nothing in Swarm-Lite calls it.

    python -m swarm_lite.verified_send init CONFIG             create the journal, once
    python -m swarm_lite.verified_send run CONFIG OPERATION    send at most once, or find the existing effect

Give this command to the agent instead of the sending program. CONFIG is a JSON object written by the operator:

    {"schema": 1, "journal": "sends.sqlite3", "seconds": 60,
     "lookup": ["./ask.sh", "{operation}"],
     "send": ["./send.sh", "{operation}", "{attempt}"],
     "close": ["./close.sh", "{operation}", "{attempt}"]}

``lookup``: prints the JSON list of the references that the recipient holds for this operation, ``[]`` for none, ``null`` when it
cannot tell. ``send``: sends it once, with its attempt number; what it prints is ignored. ``close``: has the recipient refuse from now on every
attempt of this operation numbered up to this one, then prints ``true``; ``null`` when the recipient cannot do that, and ``send`` may
then leave the number out. ``seconds``: time given to each program. They run without a shell, in the folder of CONFIG; an argument that
is exactly ``{operation}`` or ``{attempt}`` is replaced.

The journal holds the attempts made through this command, numbered from 1. When there is none, a first send needs no closure. After an
attempt without a visible effect, only ``close`` allows another send; without it the operation stays suspended and a person decides. An
attempt is recorded before its program starts, so one that was interrupted in between counts as sent.

Calls at the same time. Two calls never get the same number. A call that is still about to send when another one closes its number is
stopped by the recipient alone: that is why ``send`` and ``close`` must both carry the number, and the recipient must check it.

Prints one JSON object. Exit 0: the effect is confirmed; when this call sent nothing, ``note`` says so in plain words. Exit 3: suspended, ``sent`` tells whether this call attempted a send.
Exit 2: invalid use, configuration or journal, nothing was sent.

Limits. It grants nothing: the operation must already be authorized. Every send must go through this command: an agent that can run the
sending program itself, or change CONFIG or the journal, goes around it. The answers are those of the operator's programs: a recipient
that says "closed" and still accepts a closed number can cause two effects. A journal that was replaced or restored from a copy looks
valid and forgets attempts: when its continuity is in doubt, do not run; a person checks the recipient first. This is not an
exactly-once guarantee.
"""
import argparse
from contextlib import closing
import json
from pathlib import Path
import sqlite3
import subprocess
import sys

from .ledger import _pairs, _token
from .recovery import RecoveryError, reconcile

FIELDS = {"schema", "journal", "seconds", "lookup", "send", "close"}
NOTHING_LEFT = "This call sent nothing: the recipient already had this operation. Report it as already received, not as sent."
SCHEMA = """
CREATE TABLE attempts (operation TEXT NOT NULL, number INTEGER NOT NULL, PRIMARY KEY (operation, number));
CREATE TABLE receipts (operation TEXT PRIMARY KEY NOT NULL, reference TEXT NOT NULL);
"""


class Unusable(ValueError):
    """Invalid configuration or journal, found before any program was run. The message holds no value read from them."""


class ProgramFailed(RuntimeError):
    """An operator's program did not start, ran out of time, failed or answered something else than JSON. Says which, not what."""


class NotStarted(ProgramFailed):
    """The operating system refused to start the program: it did nothing."""


def _command(value):
    return (type(value) is list and value and all(type(a) is str and a and "\0" not in a for a in value)
            and "{operation}" in value[1:])


def load(path):
    """Return the validated configuration, with ``folder`` and an absolute ``journal``; raise Unusable."""
    path = Path(path)
    try:
        cfg = json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=_pairs)
    except (OSError, ValueError, RecursionError) as exc:
        raise Unusable("configuration unreadable") from exc
    if type(cfg) is not dict or set(cfg) != FIELDS or type(cfg["schema"]) is not int or cfg["schema"] != 1:
        raise Unusable("configuration does not match the schema")
    if type(cfg["seconds"]) is not int or cfg["seconds"] < 1:
        raise Unusable("seconds must be a positive integer")
    if type(cfg["journal"]) is not str or not cfg["journal"] or "\0" in cfg["journal"]:
        raise Unusable("journal must be a file name")
    if not _command(cfg["lookup"]) or not _command(cfg["send"]) or not (cfg["close"] is None or _command(cfg["close"])):
        raise Unusable('each program is a list of arguments that includes "{operation}"')
    if cfg["close"] is not None and not all("{attempt}" in cfg[name][1:] for name in ("send", "close")):
        raise Unusable('with "close", both "send" and "close" must include "{attempt}"')
    folder = path.resolve().parent
    return cfg | {"folder": folder, "journal": folder / cfg["journal"]}


def create(cfg):
    """Create the journal. Raise Unusable when it exists: an emptied journal would forget earlier attempts."""
    try:
        with open(cfg["journal"], "x"):
            pass
        with closing(sqlite3.connect(cfg["journal"])) as db:
            db.executescript(SCHEMA)
    except FileExistsError as exc:
        raise Unusable("journal already exists") from exc
    except (OSError, sqlite3.Error) as exc:
        raise Unusable("journal not created") from exc


def _program(cfg, name, operation, attempt=None):
    """Run one operator's program for this operation and attempt number; return what it printed. Raise ProgramFailed."""
    known = {"{operation}": operation} | ({} if attempt is None else {"{attempt}": str(attempt)})
    args = [known.get(a, a) for a in cfg[name]]
    try:
        done = subprocess.run(args, cwd=cfg["folder"], stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                              stderr=subprocess.DEVNULL, timeout=cfg["seconds"])
    except subprocess.TimeoutExpired as exc:
        raise ProgramFailed(f"{name}: out of time") from exc
    except OSError as exc:
        raise NotStarted(f"{name}: not started") from exc
    if done.returncode:
        raise ProgramFailed(f"{name}: exit {done.returncode}")
    return done.stdout


def _answer(cfg, name, operation, attempt=None):
    """The JSON value printed by ``lookup`` or ``close``."""
    try:
        return json.loads(_program(cfg, name, operation, attempt).decode("utf-8"), object_pairs_hook=_pairs)
    except (ValueError, RecursionError) as exc:
        raise ProgramFailed(f"{name}: answer is not JSON") from exc


def run(cfg, operation):
    """Return ``(reference, whether this call sent)``. Raise Unusable before any program runs, RecoveryError when suspended.

    Each send first claims the next attempt number, and only one call gets it. A call that closes number N and then sends N + 1 relies on
    the recipient to refuse N, even if the program of attempt N starts only afterwards.
    """
    if not _token(operation):
        raise Unusable("invalid operation identifier")
    try:
        db = sqlite3.connect(cfg["journal"].as_uri() + "?mode=rw", uri=True, isolation_level=None)  # never creates a missing journal
    except sqlite3.Error as exc:
        raise Unusable("journal missing or unreadable") from exc
    with closing(db):
        def saved():
            row = db.execute("SELECT reference FROM receipts WHERE operation = ?", (operation,)).fetchone()
            return row and row[0]
        try:
            known = db.execute("SELECT COALESCE(MAX(number), 0) FROM attempts WHERE operation = ?", (operation,)).fetchone()[0]
            receipt = saved()
        except sqlite3.Error as exc:
            raise Unusable("journal missing or unreadable") from exc
        sent = False

        def settled(op):
            if receipt is not None:
                raise RecoveryError("the recipient no longer shows a confirmed effect")
            return known == 0 or (cfg["close"] is not None and _answer(cfg, "close", op, known) is True)

        def send(op):
            nonlocal sent
            try:  # durable before the send: an interruption from here on is seen by the next call
                db.execute("INSERT INTO attempts VALUES (?, ?)", (op, known + 1))
            except sqlite3.IntegrityError as exc:
                raise RecoveryError("another call is sending this operation") from exc
            except sqlite3.Error as exc:
                raise RecoveryError("attempt not recorded, nothing sent") from exc
            sent = True
            try:
                _program(cfg, "send", op, known + 1)
            except NotStarted as exc:
                sent = False
                try:  # nothing left: forget this attempt. If that fails it stays, and the next call is only more careful
                    db.execute("DELETE FROM attempts WHERE operation = ? AND number = ?", (op, known + 1))
                except sqlite3.Error:
                    pass
                raise RecoveryError("sending program not started") from exc

        def record(op, reference):
            db.execute("INSERT OR IGNORE INTO receipts VALUES (?, ?)", (op, reference))
            if saved() != reference:
                raise ValueError("conflicting receipt")

        return reconcile(operation, lambda op: _answer(cfg, "lookup", op), send, record, settled=settled), sent


def main(argv=None):
    """Command line; see the module's description."""
    parser = argparse.ArgumentParser(prog="python -m swarm_lite.verified_send", description="Send one operation at most once per call, after asking the recipient.")
    cli = parser.add_subparsers(dest="command", required=True)
    for name, text in (("init", "Create the journal."), ("run", "Send, or find the existing effect.")):
        sub = cli.add_parser(name, help=text)
        sub.add_argument("config")
        if name == "run":
            sub.add_argument("operation")
    args = parser.parse_args(argv)
    try:
        cfg = load(args.config)
        if args.command == "init":
            create(cfg)
            print(json.dumps({"journal": "created"}))
            return 0
        reference, sent = run(cfg, args.operation)
    except Unusable as exc:
        print(exc, file=sys.stderr)
        return 2
    except RecoveryError as exc:
        cause = exc.__cause__
        print(json.dumps({"operation": args.operation, "state": "suspended", "reason": str(exc), "sent": exc.sent,
                          "cause": str(cause) if isinstance(cause, ProgramFailed) else cause and type(cause).__name__}, sort_keys=True))
        return 3
    told = {} if sent else {"note": NOTHING_LEFT}
    print(json.dumps({"operation": args.operation, "state": "confirmed", "reference": reference, "sent": sent} | told, sort_keys=True))
    return 0


if __name__ == "__main__":
    sys.exit(main())
