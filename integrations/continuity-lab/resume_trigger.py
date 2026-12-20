"""Opt-in, one-shot resume trigger for a stopped thread whose next task became ready.

Hooks run inside an active turn; they cannot wake a thread that has already
stopped. This trigger is the missing external piece. An event source (a
receipt writer, a path unit, cron) calls it once per event:

    python3 -IB resume_trigger.py fire --config RESUME.json --task B --revision 2

It resumes the *same* native session only when the Lite ledger shows that task
``ready`` and still available at exactly that revision for that scope. It claims
the (scope, task, revision) atomically before launching, so a repeated event
never launches twice; a claim whose outcome is unknown is never replayed. The
launch uses the operator's fixed argv (no shell) plus one neutral message. The
message restates the ready task; it adds no permission and withdraws none. Nothing here proves
that the agent acted: check the first useful act and its effect separately.

With an optional ``postcheck`` config entry, the trigger then checks the
declared postconditions on the project files (cold, via postcheck). If they do
not hold, it resumes the same thread once more with the correction report and
checks again. Never more than one correction per claim, and only if the task is
still ready at the same revision and no turn of the session is active (else exit
3 or 7, no correction). The ledger counts the launches made under each claim.

``tick --config RESUME.json`` is for a periodic caller (the operator's own timer;
this repository ships none). One pass, at most one launch: it looks up the ready,
available, never-claimed tasks of the configured session and fires the first one
by name. It does nothing if another pass runs, a client process carries the
session id, the session transcript changed recently or memory is low. These
limits come from the required ``tick`` config entry; there is no default.

Exit codes: 0 launched (and postconditions hold, when configured), 3 not ready
(no launch), 4 already claimed (no launch), 2 invalid input, 5 launch failed
(claim kept), 6 postconditions still unmet after the single correction,
7 thread still active (no claim, no launch; a later event may retry). After a
first launch whose postconditions fail, 3 and 7 also mean "correction refused"
(``reason`` starts with ``correction_refused:``; the claim is kept, never replayed).
``tick`` adds 8: pass skipped (another pass holds the lock, or memory is low).
"""
import argparse
import json
import os
from pathlib import Path
import sqlite3
import subprocess
import sys
import time

if __name__ == "__main__":
    sys.dont_write_bytecode = True
    sys.path.insert(0, str(Path(__file__).resolve().parent))

from reprise import connect, lab_input, ready_at, state_path
from postcheck import COMPLETE, evaluate, observe_tree

MESSAGE = ("Événement après ton dernier arrêt : la tâche {task} est prête à la révision {revision} "
           "(enregistrée dans le registre). L’état a changé depuis ton dernier tour : relis maintenant "
           "les fichiers et préconditions réels avant de conclure, sans te fier à ce que tu avais vu. "
           "Dossier du projet (chemins relatifs à partir d’ici) : {project}. "
           "Reprends-la dans ce même fil si tes conditions sont remplies. "
           "La condition « {task} prête » est remplie : fais ce que ta consigne autorise dans ce cas ; "
           "si elle pose une autre condition, vérifie-la d’abord. "
           "Ce message n’ajoute aucun droit à ta consigne et n’en retire aucun.")


def read_config(path):
    """Validate the operator file: client argv prefix, session, project directory.

    ``{"argv": ["claude", "-p", "--resume", "{session}", ...], "session": "...",
    "project": "/abs/dir"}``. ``{session}`` is the only placeholder; the message
    is appended last. The project must be canonical; it defines the ledger scope.
    """
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    if (not isinstance(data, dict) or not {"argv", "session", "project"} <= set(data)
            or not set(data) <= {"argv", "session", "project", "postcheck", "tick"}
            or not isinstance(data["argv"], list) or not data["argv"]
            or not all(isinstance(a, str) and a for a in data["argv"])
            or not isinstance(data["session"], str) or not data["session"].strip()
            or not isinstance(data["project"], str)):
        raise ValueError("invalid resume config")
    project = Path(data["project"])
    if not project.is_absolute() or project.resolve(strict=True) != project or not project.is_dir():
        raise ValueError("project must be a canonical directory")
    if "postcheck" in data:
        pc = data["postcheck"]
        if (not isinstance(pc, dict) or set(pc) != {"spec", "spec_sha256"}
                or not isinstance(pc["spec"], dict) or not isinstance(pc["spec_sha256"], str)):
            raise ValueError("invalid postcheck entry")
    if "tick" in data:
        t = data["tick"]
        if (not isinstance(t, dict) or set(t) != {"transcript", "quiet_seconds", "min_available_mb"}
                or not isinstance(t["transcript"], str) or not Path(t["transcript"]).is_absolute()
                or any(type(t[k]) is not int or t[k] < 1 for k in ("quiet_seconds", "min_available_mb"))):
            raise ValueError("invalid tick entry")
    return data


def active_session(session, *, proc="/proc"):
    """Return the PIDs of this user's processes whose argv carries the session id.

    Linux-only, best effort: a native client resuming or running that session is
    taken as an active turn. The current process is ignored. Absence proves
    nothing about other machines or clients that hide their arguments.
    """
    me, uid, found = os.getpid(), os.getuid(), []
    for entry in Path(proc).iterdir():
        if not entry.name.isdigit() or int(entry.name) == me:
            continue
        try:
            if entry.stat().st_uid != uid:
                continue
            argv = (entry / "cmdline").read_bytes().split(b"\0")
        except OSError:
            continue
        if session.encode() in argv:
            found.append(int(entry.name))
    return found

def _schema(db):
    """Create the claims table; add the launch counter to a ledger made before it (19 Dec 2026)."""
    db.execute("CREATE TABLE IF NOT EXISTS resume_claims (project TEXT, session TEXT, task TEXT, "
               "rev INTEGER, status TEXT, claimed_ns INTEGER, launched_ns INTEGER, exit_code INTEGER, "
               "launches INTEGER NOT NULL DEFAULT 0, PRIMARY KEY(project, session, task, rev))")
    if "launches" not in {r[1] for r in db.execute("PRAGMA table_info(resume_claims)")}:
        db.execute("ALTER TABLE resume_claims ADD COLUMN launches INTEGER NOT NULL DEFAULT 0")


def claim(db, scope, task, revision):
    """Atomically check readiness and claim one launch. Return (ok, reason)."""
    with db:
        db.execute("BEGIN IMMEDIATE")
        _schema(db)
        row = db.execute("SELECT rev, state, available FROM tasks WHERE project=? AND session=? AND task=?",
                         (*scope, task)).fetchone()
        if row is None or row[0] != revision or row[1] != "ready" or row[2] != 1:
            return False, "not_ready"
        prior = db.execute("SELECT status FROM resume_claims WHERE project=? AND session=? AND task=? AND rev=?",
                           (*scope, task, revision)).fetchone()
        if prior:
            return False, "already_claimed:" + prior[0]
        db.execute("INSERT INTO resume_claims (project, session, task, rev, status, claimed_ns) VALUES (?,?,?,?,?,?)",
                   (*scope, task, revision, "claimed", time.time_ns()))
    return True, "claimed"


def settle(db, scope, task, revision, status, exit_code=None, launched=0):
    """Record a claim's latest status and exit code; ``launched`` adds client starts to its counter."""
    with db:
        db.execute("UPDATE resume_claims SET status=?, launched_ns=?, exit_code=?, launches=launches+? "
                   "WHERE project=? AND session=? AND task=? AND rev=?",
                   (status, time.time_ns(), exit_code, launched, *scope, task, revision))


def fire(config_path, task, revision, *, ledger=None, run=subprocess.run, active=active_session):
    """Check, claim and launch once. Return (exit_code, result dict). No retry."""
    cfg = read_config(config_path)
    scope = (cfg["project"], cfg["session"])
    busy = active(cfg["session"])
    if busy:
        return 7, {"launched": False, "reason": "active_turn", "pids": busy}
    db = connect(ledger or state_path())
    try:
        ok, reason = claim(db, scope, task, revision)
        if not ok:
            return (3 if reason == "not_ready" else 4), {"launched": False, "reason": reason}
        base = [a.replace("{session}", cfg["session"]) for a in cfg["argv"]]

        def launch(message):
            return run(base + [message], cwd=cfg["project"], stdin=subprocess.DEVNULL,
                       capture_output=True, text=True)

        try:
            child = launch(MESSAGE.format(task=task, revision=revision, project=cfg["project"]))
        except OSError as error:
            settle(db, scope, task, revision, "launch_failed")
            return 5, {"launched": False, "reason": "launch_failed:" + type(error).__name__}
        settle(db, scope, task, revision, "exited", child.returncode, launched=1)
        result = {"launched": True, "exit_code": child.returncode, "stdout": child.stdout[-20000:]}
        if "postcheck" not in cfg:
            return 0, result
        pc = cfg["postcheck"]

        def check():
            try:
                obs = observe_tree(cfg["project"])
            except OSError:
                obs = None
            return evaluate(pc["spec"], pc["spec_sha256"], obs, obs and obs["state_sha256"])

        verdict = check()
        result["postcheck"] = [verdict["decision"]]
        if verdict["decision"] == COMPLETE:
            settle(db, scope, task, revision, "verified", child.returncode)
            return 0, result
        # The correction must not outlive the decision that allowed the first launch (Jarvis review, 19 Dec 2026).
        busy = active(cfg["session"])
        ready, why = ready_at(db, cfg["project"], cfg["session"], task, revision)
        if busy or not ready:
            why = "active_turn" if busy else why
            settle(db, scope, task, revision, "correction_refused:" + why, child.returncode)
            result["reason"] = "correction_refused:" + why
            return (7 if busy else 3), result
        settle(db, scope, task, revision, "correcting", child.returncode)
        try:
            again = launch(verdict["reason"])
        except OSError as error:
            settle(db, scope, task, revision, "correction_launch_failed")
            result["reason"] = "correction_launch_failed:" + type(error).__name__
            return 5, result
        verdict = check()
        result["postcheck"].append(verdict["decision"])
        result["correction_stdout"] = again.stdout[-20000:]
        done = verdict["decision"] == COMPLETE
        settle(db, scope, task, revision, "verified_after_correction" if done else "unmet_after_correction",
               again.returncode, launched=1)
        return (0 if done else 6), result
    finally:
        db.close()


def available_mb(meminfo="/proc/meminfo"):
    """Return Linux's MemAvailable in MiB. Raise ValueError if the kernel does not report it."""
    for line in Path(meminfo).read_text().splitlines():
        if line.startswith("MemAvailable:"):
            return int(line.split()[1]) // 1024
    raise ValueError("MemAvailable not reported")


def next_ready(db, scope):
    """Return (task, revision) of the first ready, available, never-claimed task by name, or None. Read-only."""
    claims = db.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name='resume_claims'").fetchone()
    unclaimed = ("AND NOT EXISTS (SELECT 1 FROM resume_claims c WHERE c.project=t.project "
                 "AND c.session=t.session AND c.task=t.task AND c.rev=t.rev) ") if claims else ""
    return db.execute("SELECT task, rev FROM tasks t WHERE project=? AND session=? AND state='ready' "
                      "AND available=1 " + unclaimed + "ORDER BY task LIMIT 1", scope).fetchone()


def tick(config_path, *, ledger=None, run=subprocess.run, active=active_session, memory=available_mb):
    """Run one periodic pass; launch at most one task through ``fire``. Return (exit_code, result dict).

    An exclusive, non-blocking lock next to the ledger is held until the client
    exits, so passes never overlap. Raise ValueError without a ``tick`` entry and
    OSError if the transcript is missing: an unobservable session is not resumed.
    A transcript quiet for ``quiet_seconds`` is evidence of a stopped turn, not
    proof: a long tool call may write nothing. ``fire`` rechecks activity and claims.
    """
    import fcntl  # POSIX only; ``fire`` stays importable elsewhere

    cfg = read_config(config_path)
    if "tick" not in cfg:
        raise ValueError("tick entry required")
    limits, ledger = cfg["tick"], Path(ledger or state_path())
    lock = os.open(ledger.with_name("resume-tick.lock"), os.O_RDWR | os.O_CREAT | os.O_NOFOLLOW, 0o600)
    try:
        try:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            return 8, {"launched": False, "reason": "pass_running"}
        busy = active(cfg["session"])
        if busy:
            return 7, {"launched": False, "reason": "active_turn", "pids": busy}
        idle = time.time() - os.stat(limits["transcript"]).st_mtime
        if idle < limits["quiet_seconds"]:
            return 7, {"launched": False, "reason": "recent_activity", "idle_seconds": int(idle)}
        free = memory()
        if free < limits["min_available_mb"]:
            return 8, {"launched": False, "reason": "low_memory", "available_mb": free}
        db = connect(ledger)
        try:
            found = next_ready(db, (cfg["project"], cfg["session"]))
        finally:
            db.close()
        if found is None:
            return 3, {"launched": False, "reason": "nothing_ready"}
        code, result = fire(config_path, *found, ledger=ledger, run=run, active=active)
        return code, {"task": found[0], "revision": found[1], **result}
    finally:
        os.close(lock)


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = parser.add_subparsers(dest="mode", required=True)
    p = sub.add_parser("fire")
    p.add_argument("--config", required=True)
    p.add_argument("--task", required=True)
    p.add_argument("--revision", required=True, type=int)
    p = sub.add_parser("tick")
    p.add_argument("--config", required=True)
    a = parser.parse_args()
    try:
        path = lab_input(a.config)
        code, result = tick(path) if a.mode == "tick" else fire(path, a.task, a.revision)
    except (OSError, ValueError, sqlite3.Error) as error:
        parser.exit(2, f"resume_trigger: {type(error).__name__}. No launch.\n")
    print(json.dumps(result, ensure_ascii=False))
    return code


if __name__ == "__main__":
    sys.exit(main())
