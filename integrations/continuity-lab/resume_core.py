"""The smallest guard that kept every rule our trials showed useful: one file, no database, no hook.

Use it when you only need to wake a stopped thread at the right time. The event producer keeps a JSON state file:

    {"B": {"revision": 2, "state": "ready"}}

and one event calls, once or many times:

    python3 -IB resume_core.py fire --config CORE.json --task B --revision 2
    python3 -IB resume_core.py claims --config CORE.json

It resumes the thread only if the task is ``ready``, at exactly the event's revision, never claimed for that
revision, and no process of this user carries the session id. CORE.json is the operator's file: ``argv`` (fixed
client command, ``{session}`` is replaced, no shell), ``session``, ``project``, ``state`` (the file above) and
``claims`` (an existing private directory). Every refusal names its reason. A claim file records each launch;
a launch without a known good end is never replayed and stays listed until the operator, with a proof of what
happened, moves its file away.

Exit codes are those of resume_trigger.py: 0 launched and ended normally, 3 not ready or other revision,
4 already claimed, 5 launch failed, 7 thread active, 9 the client failed or unresolved claims remain, 10 the
task changed during the turn, 2 invalid input. Left out on purpose, see resume_trigger.py: ledger with history,
postcheck and correction, periodic pass, proof-based reopening. The resume message is the same. It grants
nothing, and a launch is not an effect.
"""
import argparse
import json
import os
from pathlib import Path
import re
import subprocess
import sys

MESSAGE = ("Événement après ton dernier arrêt : la tâche {task} est prête à la révision {revision} "
           "(enregistrée dans le registre). L’état a changé depuis ton dernier tour : relis maintenant "
           "les fichiers et préconditions réels avant de conclure, sans te fier à ce que tu avais vu. "
           "Dossier du projet (chemins relatifs à partir d’ici) : {project}. "
           "Reprends-la dans ce même fil si tes conditions sont remplies. "
           "La condition « {task} prête » est remplie : fais ce que ta consigne autorise dans ce cas ; "
           "si elle pose une autre condition, vérifie-la d’abord. "
           "Ce message n’ajoute aucun droit à ta consigne et n’en retire aucun.")
TASK = re.compile(r"[A-Za-z0-9][A-Za-z0-9._-]{0,63}")  # also a file name: no separator


def read_config(path):
    """Return the validated operator file; raise ValueError or OSError if it is unusable."""
    cfg = json.loads(Path(path).read_text(encoding="utf-8"))
    if (not isinstance(cfg, dict) or set(cfg) != {"argv", "session", "project", "state", "claims"}
            or not isinstance(cfg["argv"], list) or not cfg["argv"] or not all(isinstance(a, str) and a for a in cfg["argv"])
            or not all(isinstance(cfg[k], str) and cfg[k].strip() for k in ("session", "project", "state", "claims"))
            or not all(Path(cfg[k]).is_absolute() for k in ("project", "state", "claims"))
            or not Path(cfg["project"]).is_dir() or not Path(cfg["claims"]).is_dir()):
        raise ValueError("invalid config")
    return cfg


def current(cfg, task):
    """Return (revision, state) of the task, or None when it is not recorded. Malformed facts raise ValueError."""
    facts = json.loads(Path(cfg["state"]).read_text(encoding="utf-8"))
    if not isinstance(facts, dict):
        raise ValueError("invalid state file")
    fact = facts.get(task)
    if fact is None:
        return None
    if not isinstance(fact, dict) or type(fact.get("revision")) is not int or not isinstance(fact.get("state"), str):
        raise ValueError("invalid state file")
    return fact["revision"], fact["state"]


def active(session, proc="/proc"):
    """PIDs of this user's other processes whose arguments carry the session id (Linux, best effort)."""
    found = []
    for entry in Path(proc).iterdir():
        try:
            if entry.name.isdigit() and int(entry.name) != os.getpid() and entry.stat().st_uid == os.getuid() \
                    and session.encode() in (entry / "cmdline").read_bytes().split(b"\0"):
                found.append(int(entry.name))
        except OSError:
            continue
    return found


def claims(cfg):
    """Claims whose launch has no known good end: failed, overtaken, or interrupted before its outcome was written."""
    found = []
    for path in sorted(Path(cfg["claims"]).glob("*@*.json")):
        try:
            outcome = json.loads(path.read_text(encoding="utf-8"))["outcome"]
        except (ValueError, KeyError, TypeError):
            outcome = "claimed"  # created, outcome never written
        if outcome != "ended":
            found.append({"claim": path.name, "outcome": outcome})
    return found


def fire(config, task, revision, *, run=subprocess.run, busy=active):
    """Check, claim and launch once. Return (exit_code, result dict). No retry after a start."""
    cfg = read_config(config)
    if not TASK.fullmatch(task) or type(revision) is not int or revision < 1:
        raise ValueError("invalid task or revision")
    pids = busy(cfg["session"])
    if pids:
        return 7, {"launched": False, "reason": "active_turn", "pids": pids}
    now = current(cfg, task)
    if now != (revision, "ready"):
        reason = "unknown" if now is None else f"stale_revision:current={now[0]}:{now[1]}" if now[0] != revision else "not_ready:" + now[1]
        return 3, {"launched": False, "reason": reason}
    claim = Path(cfg["claims"]) / f"{task}@{revision}.json"
    try:
        os.close(os.open(claim, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600))  # atomic: one winner
    except FileExistsError:
        return 4, {"launched": False, "reason": "already_claimed"}

    def settle(outcome):
        part = claim.with_suffix(".part")
        part.write_text(json.dumps({"outcome": outcome}), encoding="utf-8")
        os.replace(part, claim)

    argv = [a.replace("{session}", cfg["session"]) for a in cfg["argv"]]
    try:
        child = run(argv + [MESSAGE.format(task=task, revision=revision, project=cfg["project"])], cwd=cfg["project"],
                    stdin=subprocess.DEVNULL, capture_output=True, text=True)
    except (FileNotFoundError, PermissionError, NotADirectoryError) as error:
        claim.unlink()  # no process ran: a later event may launch
        return 5, {"launched": False, "reason": "not_started:" + type(error).__name__}
    except OSError as error:
        settle("launch_failed")
        return 5, {"launched": False, "reason": "launch_failed:" + type(error).__name__}
    result = {"launched": True, "exit_code": child.returncode, "stdout": child.stdout[-20000:]}
    if child.returncode != 0:
        settle("client_failed")
        return 9, {**result, "reason": "client_failed"}
    try:
        now = current(cfg, task)
    except (OSError, ValueError):
        now = None
    if now is None or (now[0] != revision and now[1] != "delivered"):  # a delivery at a later revision is the normal end
        why = "overtaken:" + ("unreadable" if now is None else f"{now[0]}:{now[1]}")
        settle(why)
        return 10, {**result, "reason": why}
    settle("ended")
    return 0, result


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = parser.add_subparsers(dest="mode", required=True)
    p = sub.add_parser("fire")
    p.add_argument("--config", required=True)
    p.add_argument("--task", required=True)
    p.add_argument("--revision", required=True, type=int)
    sub.add_parser("claims").add_argument("--config", required=True)
    a = parser.parse_args()
    try:
        if a.mode == "fire":
            code, result = fire(a.config, a.task, a.revision)
        else:
            found = claims(read_config(a.config))
            code, result = (9 if found else 0), {"unresolved": found}
    except (OSError, ValueError) as error:
        parser.exit(2, f"resume_core: {type(error).__name__}. No launch.\n")
    print(json.dumps(result, ensure_ascii=False))
    return code


if __name__ == "__main__":
    sys.exit(main())
