"""P0-02 R2: serial recovery across real process exits, with synthetic local data.

Run via python -B campaigns/recovery_r2.py NEW_DIRECTORY. A separate process
commits every simulated delivery, duplicates included. No model or network.
The caller supplies an admitted storage location. No existing run is reused.
"""
import argparse
import json
import os
from pathlib import Path
import sqlite3
import subprocess
import sys

SCRIPT = Path(__file__).resolve()
sys.path.insert(0, str(SCRIPT.parents[1]))
from swarm_lite.recovery import RecoveryError, reconcile  # noqa: E402

CUT, REFUSED = 73, 74  # Fixture signals, distinct from an unhandled child failure.
PAYLOAD = "review synthetic rule 17"
PHASES = ("initial", "retry1", "retry2", "fresh", "distinct")
FAULTS = ("before", "after", "blind", "lost", "ambiguous", "silent")


def recipient(action, key):
    """Persist each request in recipient.db and print matching committed references.

    The test recipient accepts duplicate sends. SQLite errors stop the child.
    A silent lookup returns JSON null, never an empty delivery history.
    """
    if action not in ("send", "lookup", "silent"):
        raise ValueError("unknown fixture request")
    with sqlite3.connect("file:recipient.db?mode=rw", uri=True) as db:
        db.execute("INSERT INTO requests VALUES (?, ?)", (action, key))
        if action == "send":
            db.execute("INSERT INTO effects VALUES (?, ?)", (key, PAYLOAD))
        refs = [str(row[0]) for row in db.execute("SELECT rowid FROM effects WHERE id=? ORDER BY rowid", (key,))]
    print(json.dumps(None if action == "silent" else refs))


def request(action, key):
    """Ask the separate recipient process. Invalid output or failure propagates."""
    return json.loads(subprocess.check_output([sys.executable, "-IB", str(SCRIPT), "recipient", action, key]))


def worker(case, phase):
    """Handle one authorized fixture request in a new interpreter.

    The test exits deliberately at the selected boundary. The blind control
    repeats an effect. All other sends use the public reconciliation function.
    """
    key = "B" if phase == "distinct" else "A"
    with sqlite3.connect("file:local.db?mode=rw", uri=True) as db:
        if db.execute("SELECT 1 FROM receipts WHERE id=?", (key,)).fetchone():
            return
        if phase == "initial" and case == "before":
            os._exit(CUT)

        def send(op):
            """Commit remotely before the simulated crash, without a local receipt."""
            request("send", op)
            if phase == "initial" and case not in ("nominal", "before"):
                os._exit(CUT)

        def record(op, ref):
            """Save the confirmed reference in the current local transaction."""
            saved = db.execute("SELECT ref FROM receipts WHERE id=?", (op,)).fetchone()
            if saved is None:
                db.execute("INSERT INTO receipts VALUES (?, ?)", (op, ref))
            elif saved != (ref,):
                raise ValueError("conflicting receipt")

        if case == "blind" and phase == "retry1":
            record(key, request("send", key)[-1])
            return
        action = "silent" if case == "silent" and phase == "retry1" else "lookup"
        try:
            # This recipient commits before it answers and calls are serial: nothing can still be on its way.
            reconcile(key, lambda op: request(action, op), send, record, settled=lambda op: True)
        except RecoveryError as exc:
            expected = {"silent": "recipient did not answer", "ambiguous": "several receipts for one operation"}
            if exc.sent or str(exc) != expected.get(case):
                raise RuntimeError("unexpected recovery failure") from None
            raise SystemExit(REFUSED)


def check_case(folder, case, log):
    """Judge one new isolated case by reading both stores after each child exit.

    Require an exact effect history, including a distinct second order with
    identical content. Raise on mismatched status, journal or local receipt.
    """
    folder.mkdir(mode=0o700)
    remote, local = folder / "recipient.db", folder / "local.db"
    with sqlite3.connect(remote) as db:
        db.execute("CREATE TABLE requests (action TEXT, id TEXT)")
        db.execute("CREATE TABLE effects (id TEXT, payload TEXT)")
    with sqlite3.connect(local) as db:
        db.execute("CREATE TABLE receipts (id TEXT PRIMARY KEY, ref TEXT)")
    previous = []
    for phase in PHASES:
        if phase == "fresh" and case == "lost":
            with sqlite3.connect(local) as db:
                db.execute("DELETE FROM receipts WHERE id='A'")
        if phase == "retry1" and case == "ambiguous":
            # Seed an independently observed second effect before the lookup.
            with sqlite3.connect(remote) as db:
                db.execute("INSERT INTO effects VALUES ('A', ?)", (PAYLOAD,))
        child = subprocess.run([sys.executable, "-IB", str(SCRIPT), "worker", case, phase], cwd=folder)
        with sqlite3.connect(remote) as db:
            events = db.execute("SELECT action,id FROM requests ORDER BY rowid").fetchall()
            effects = db.execute("SELECT id,payload FROM effects ORDER BY rowid").fetchall()
        with sqlite3.connect(local) as db:
            receipts = db.execute("SELECT id,ref FROM receipts ORDER BY id").fetchall()
        entry = dict(case=folder.name, phase=phase, status=child.returncode,
                     requests=events, effects=effects, receipts=receipts)
        log.write(json.dumps(entry) + "\n")
        log.flush()
        os.fsync(log.fileno())
        initial = phase == "initial"
        distinct = phase == "distinct"
        crashed = initial and case != "nominal"
        refused = (case == "ambiguous" and not initial and not distinct) or (case == "silent" and phase == "retry1")
        status = CUT if crashed else REFUSED if refused else 0
        count = 0 if initial and case == "before" else 1
        if not initial and case in ("blind", "ambiguous"):
            count = 2
        expected = [("A", PAYLOAD)] * count + ([("B", PAYLOAD)] if distinct else [])
        saved = [] if crashed or refused or case == "ambiguous" else [("A", str(count))]
        if distinct:
            saved.append(("B", str(count + 1)))
        if child.returncode != status or effects != expected or receipts != saved:
            raise AssertionError(f"{folder.name}/{phase}: unexpected exit, effects or receipts")
        if case == "lost" and phase == "fresh" and events[len(previous):] != [("lookup", "A")]:
            raise AssertionError("missing lookup after losing the restored receipt")
        previous = events


def run(folder):
    """Run each fault after a fresh witness, preserving raw evidence on failure.

    The directory must be new. Only a successful run creates complete.json.
    No timeout, retry, model call, service configuration or cleanup is implied.
    """
    folder.mkdir(mode=0o700)
    with (folder / "phases.jsonl").open("x", encoding="utf-8") as log:
        for case in FAULTS:
            check_case(folder / ("control_" + case), "nominal", log)
            check_case(folder / case, case, log)
    summary = {"controls": len(FAULTS), "faults": list(FAULTS), "phases": 2 * len(FAULTS) * len(PHASES)}
    (folder / "complete.json").write_text(json.dumps(summary) + "\n", encoding="utf-8")
    print(json.dumps(summary))


if __name__ == "__main__":
    if len(sys.argv) == 4 and sys.argv[1] == "recipient":
        recipient(*sys.argv[2:])
    elif len(sys.argv) == 4 and sys.argv[1] == "worker":
        worker(*sys.argv[2:])
    else:
        parser = argparse.ArgumentParser(description=__doc__)
        parser.add_argument("output", type=Path)
        run(parser.parse_args().output)
