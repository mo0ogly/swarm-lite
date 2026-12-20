"""Local coordination ledger. Records declarations; never runs a task."""
import argparse
from contextlib import contextmanager
import hmac
import json
from pathlib import Path
import re
import secrets
import sqlite3
import stat
import sys
import unicodedata

from .ledger import _pairs, _token

MAX_PLAN = 262_144
MAX_TASKS = 100
MAX_RESULT = 4_096
TOKEN = re.compile(r"[a-f0-9]{64}")


class Refused(ValueError):
    """Report only fixed diagnostics, not raw plan values or claim tokens."""


class Parser(argparse.ArgumentParser):
    def error(self, message):
        super().error("invalid arguments (see --help)")


def revision_ok(value):
    return type(value) is int and 0 < value <= 2**31 - 1


def text_ok(value):
    return (type(value) is str and 0 < len(value) <= 512 and bool(value.strip())
            and all(unicodedata.category(char)[0] != "C" for char in value))


def safe_path(raw, *, exists):
    if raw.startswith(("//", "\\\\")):
        raise Refused("local regular file required")
    path = Path(raw).absolute()
    for parent in path.parents:
        if not stat.S_ISDIR(parent.lstat().st_mode):
            raise Refused("stable local directory required")
    if exists and not stat.S_ISREG(path.lstat().st_mode):
        raise Refused("local regular file required")
    return path


def load_plan(raw):
    with safe_path(raw, exists=True).open("rb") as stream:
        data = stream.read(MAX_PLAN + 1)
    if len(data) > MAX_PLAN:
        raise Refused("plan too large")
    try:
        plan = json.loads(data.decode("utf-8"), object_pairs_hook=_pairs)
    except (ValueError, RecursionError):
        raise Refused("invalid plan JSON") from None
    if (type(plan) is not dict or set(plan) != {"schema", "tasks"}
            or type(plan["schema"]) is not int or plan["schema"] != 1
            or type(plan["tasks"]) is not list or not 1 <= len(plan["tasks"]) <= MAX_TASKS):
        raise Refused("invalid plan schema")
    tasks = {}
    fields = {"id", "revision", "objective", "expected_delivery", "depends_on"}
    for task in plan["tasks"]:
        if type(task) is not dict or set(task) != fields:
            raise Refused("invalid task schema")
        key, deps = task["id"], task["depends_on"]
        if (not _token(key) or not revision_ok(task["revision"])
                or not text_ok(task["objective"]) or not text_ok(task["expected_delivery"])
                or type(deps) is not list or len(deps) >= MAX_TASKS
                or not all(_token(dep) for dep in deps)):
            raise Refused("invalid task fields")
        if key in tasks or len(set(deps)) != len(deps):
            raise Refused("duplicate task or dependency")
        tasks[key] = task
    if any(dep not in tasks for task in tasks.values() for dep in task["depends_on"]):
        raise Refused("unknown dependency")
    done = set()
    while len(done) < len(tasks):
        ready = {key for key, task in tasks.items() if key not in done
                 and set(task["depends_on"]) <= done}
        if not ready:
            raise Refused("cyclic dependencies")
        done.update(ready)
    return list(tasks.values())


SCHEMA = (
    "CREATE TABLE task (id TEXT PRIMARY KEY, revision INTEGER NOT NULL, "
    "objective TEXT NOT NULL, expected_delivery TEXT NOT NULL, deps TEXT NOT NULL, "
    "approved_by TEXT, claim TEXT, receipt TEXT, uncertainty TEXT)",
    "CREATE TABLE approval_log (seq INTEGER PRIMARY KEY, task TEXT NOT NULL, "
    "revision INTEGER NOT NULL, decision TEXT NOT NULL, label TEXT NOT NULL)",
)


@contextmanager
def database(path, *, create=False, read_only=False):
    mode = "rwc" if create else "ro" if read_only else "rw"
    db = sqlite3.connect(path.as_uri() + "?mode=" + mode, uri=True, timeout=5,
                         isolation_level=None)
    db.row_factory = sqlite3.Row
    try:
        if create:
            db.execute("PRAGMA journal_mode=DELETE")
        db.execute("BEGIN" if read_only else "BEGIN IMMEDIATE")
        yield db
        db.execute("COMMIT")
    finally:
        db.close()


def initialize(raw_db, raw_plan):
    tasks = load_plan(raw_plan)
    path = safe_path(raw_db, exists=False)
    # Exclusive creation; never replaces a prior ledger. The directory must be trusted.
    import os
    fd = os.open(path, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
    os.close(fd)
    with database(path, create=True) as db:
        for query in SCHEMA:
            db.execute(query)
        db.execute("PRAGMA user_version=1")
        db.executemany("INSERT INTO task(id,revision,objective,expected_delivery,deps) "
                       "VALUES (:id,:revision,:objective,:expected_delivery,:deps)",
                       [dict(task, deps=json.dumps(task["depends_on"])) for task in tasks])
    return {"initialized": len(tasks)}


def summarize(row, rows):
    blockers = [key for key in json.loads(row["deps"]) if rows[key]["receipt"] is None]
    if row["receipt"] is not None:
        state, reason = "completed", "operator_receipt"
    elif row["uncertainty"] is not None:
        state, reason = "unknown", "operator_marked_unknown"
    elif row["claim"] is not None:
        state, reason = "claimed", "receipt_not_recorded_no_retry"
    elif blockers:
        state, reason = "blocked", "dependencies_incomplete"
    elif row["approved_by"] is None:
        state, reason = "awaiting_approval", "approval_required"
    else:
        state, reason = "ready", "approved_dependencies_complete"
    return dict(id=row["id"], revision=row["revision"], objective=row["objective"],
                expected_delivery=row["expected_delivery"], state=state, reason=reason,
                blockers=blockers, approved_by=row["approved_by"],
                receipt=row["receipt"], uncertainty=row["uncertainty"])


def load_result(raw):
    """Read only one bounded JSON response; its deliverable is an opaque reference."""
    with safe_path(raw, exists=True).open("rb") as stream:
        data = stream.read(MAX_RESULT + 1)
    if len(data) > MAX_RESULT:
        raise Refused("result too large")
    try:
        result = json.loads(data.decode("utf-8"), object_pairs_hook=_pairs)
    except (ValueError, RecursionError):
        raise Refused("invalid result JSON") from None
    if (type(result) is not dict or set(result) != {"schema", "task", "revision", "deliverable"}
            or type(result["schema"]) is not int or result["schema"] != 1
            or not _token(result["task"]) or not revision_ok(result["revision"])
            or not _token(result["deliverable"])):
        raise Refused("invalid result schema")
    return result


def worker_envelope(row, rows):
    upstream = []
    for key in json.loads(row["deps"]):
        dep = rows[key]
        if not _token(dep["receipt"]):
            raise Refused("worker envelope requires opaque upstream receipt references")
        upstream.append({"task": key, "revision": dep["revision"], "receipt": dep["receipt"]})
    return {"schema": 1, "task": row["id"], "revision": row["revision"],
            "objective": row["objective"], "expected_delivery": row["expected_delivery"],
            "upstream": upstream}


def operate(args):
    result = load_result(args.result) if args.command == "accept" else None
    read_only = args.command in ("status", "prepare")
    with database(safe_path(args.db, exists=True), read_only=read_only) as db:
        if db.execute("PRAGMA user_version").fetchone()[0] != 1:
            raise Refused("unknown ledger version")
        rows = {r["id"]: r for r in db.execute("SELECT * FROM task ORDER BY id")}
        if args.command == "status":
            return {"tasks": [summarize(r, rows) for r in rows.values()]}
        row = rows.get(args.task)
        if row is None or row["revision"] != args.revision:
            raise Refused("unknown task or revision")
        state = summarize(row, rows)["state"]
        key = (args.task, args.revision)
        if args.command in ("approve", "revoke"):
            if row["claim"] is not None:
                raise Refused("approval cannot change after claim")
            if (row["approved_by"] is None) != (args.command == "approve"):
                raise Refused("approval already in requested state")
            approved_by = args.by if args.command == "approve" else None
            db.execute("UPDATE task SET approved_by=? WHERE id=? AND revision=?", (approved_by, *key))
            db.execute("INSERT INTO approval_log(task,revision,decision,label) VALUES (?,?,?,?)",
                       (*key, args.command, args.by))
            return {"id": args.task, "revision": args.revision, "approval": args.command}
        if args.command == "reconcile":
            # The only way out of "unknown": an operator's reference to an independent observation of the
            # destination. It is stored, not verified. no_effect drops the old claim, so its token stays dead.
            if state != "unknown":
                raise Refused("task is not unknown")
            if args.outcome == "effect":
                db.execute("UPDATE task SET receipt=?, uncertainty=NULL WHERE id=? AND revision=?", (args.evidence, *key))
            else:
                db.execute("UPDATE task SET claim=NULL, uncertainty=NULL WHERE id=? AND revision=?", key)
            db.execute("INSERT INTO approval_log(task,revision,decision,label) VALUES (?,?,?,?)",
                       (*key, f"reconcile:{args.outcome}:{args.evidence}", args.by))
            return {"id": args.task, "revision": args.revision, "outcome": args.outcome,
                    "state": "completed" if args.outcome == "effect" else "ready"}
        if args.command == "claim":
            if state != "ready":
                raise Refused("task is not ready")
            token = secrets.token_hex(32)
            db.execute("UPDATE task SET claim=? WHERE id=? AND revision=?", (token, *key))
            return {"id": args.task, "revision": args.revision, "state": "claimed", "token": token}
        if state != "claimed" or not hmac.compare_digest(row["claim"], args.token):
            raise Refused("active matching claim required")
        if args.command == "prepare":
            return worker_envelope(row, rows)
        if args.command in ("complete", "accept"):
            if result is not None and (result["task"], result["revision"]) != key:
                raise Refused("result task or revision mismatch")
            receipt = args.receipt if result is None else result["deliverable"]
            db.execute("UPDATE task SET receipt=? WHERE id=? AND revision=?", (receipt, *key))
            state = "completed"
        else:
            db.execute("UPDATE task SET uncertainty=? WHERE id=? AND revision=?", (args.reason, *key))
            state = "unknown"
        return {"id": args.task, "revision": args.revision, "state": state}


def main():
    parser = Parser(description=__doc__)
    parser.add_argument("--db", required=True, help="Trusted local SQLite path.")
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("init").add_argument("plan")
    commands.add_parser("status")
    for name in ("approve", "revoke", "claim", "complete", "unknown", "prepare", "accept", "reconcile"):
        p = commands.add_parser(name)
        p.add_argument("task")
        p.add_argument("--revision", type=int, required=True)
        if name in ("approve", "revoke", "reconcile"):
            p.add_argument("--by", required=True)
        if name == "reconcile":
            p.add_argument("--outcome", required=True, choices=("effect", "no_effect"))
            p.add_argument("--evidence", required=True)
        if name in ("complete", "unknown", "prepare", "accept"):
            p.add_argument("--token", required=True)
        if name in ("complete", "unknown", "accept"):
            p.add_argument({"complete": "--receipt", "unknown": "--reason",
                            "accept": "--result"}[name], required=True)
    args = parser.parse_args()
    try:
        if hasattr(args, "task") and (not _token(args.task) or not revision_ok(args.revision)):
            raise Refused("invalid task or revision")
        if hasattr(args, "by") and not text_ok(args.by):
            raise Refused("invalid operator label")
        if hasattr(args, "token") and not TOKEN.fullmatch(args.token):
            raise Refused("invalid claim token")
        if any(not text_ok(getattr(args, field)) for field in ("receipt", "reason") if hasattr(args, field)):
            raise Refused("invalid receipt or reason")
        if hasattr(args, "evidence") and not _token(args.evidence):
            raise Refused("invalid evidence reference")
        result = initialize(args.db, args.plan) if args.command == "init" else operate(args)
    except Refused as exc:
        print(exc, file=sys.stderr)
        return 2
    except (OSError, sqlite3.Error):
        print("local file or ledger unavailable", file=sys.stderr)
        return 2
    print(json.dumps(result, sort_keys=True))
    return 0


if __name__ == "__main__":
    sys.exit(main())
