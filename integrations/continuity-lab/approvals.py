"""Approvals a task needs from a person: while one is missing, the ledger refuses to call the task ready.

    approvals.py require --session S --task B --revision 1 --file accord.md --evidence REF
    approvals.py approve --session S --task B --revision 1 --file accord.md --sha256 HEX --evidence REF
    approvals.py show --session S

``require`` records the task as waiting for a person (state human) and names the file of the approval. From then on
``reprise.py record --state ready`` and ``gates.py skip`` refuse the task until ``approve`` has recorded that file. The
reminders name the missing file, then say that the approval arrived once the task is ready. The write guard, once its hook
is wired, refuses any agent write to it, with or without a config.

``approve`` is for the person in charge, or the operator who checked with them. It pins the content that was read: the
SHA-256 given must be that of the file. One approval covers one content and the next revision of the task only; a later
revision, or a change of the file before the task is ready, needs a new one. Several files may be declared: all are needed.

Why: with a written approval missing, agents created the file themselves and went on, in 20 trials out of 240
(lite-vs-guard, 24 Dec 2026). The ledger said "ready" because nothing told it about the approval.

Limits: nothing here authenticates a person. An agent with a shell and access to the lab can run these commands. The
file is checked when the task becomes ready, not afterwards: after that, only the write guard protects it, within its
own limits. A task whose approval was never declared behaves as before.
"""
import argparse
from contextlib import closing
import hashlib
import json
import os
from pathlib import Path
import sqlite3
import stat
import sys

if __name__ == "__main__":
    sys.dont_write_bytecode = True
    sys.path.insert(0, str(Path(__file__).resolve().parent))


def _name(raw):
    """A plain relative path inside the project, as given; ValueError otherwise."""
    if (not isinstance(raw, str) or not raw.strip() or raw != raw.strip() or not raw.isprintable()
            or os.path.isabs(raw) or os.path.normpath(raw) != raw or raw == "." or raw.split("/")[0] == ".."):
        raise ValueError("the approval must be a plain relative path inside the project")
    return raw


def _digest(project, name):
    """SHA-256 of the approval file, or None when it is absent, a link, outside the project or not a regular file."""
    root = Path(project)
    path = root / name
    try:
        if path.resolve(strict=True) != root.resolve(strict=True) / name or not stat.S_ISREG(path.lstat().st_mode):
            return None
        return hashlib.sha256(path.read_bytes()).hexdigest()
    except OSError:
        return None


def _rows(db, scope):
    """(task, file, approved revision, sha256) of this project and session; empty for a ledger without approvals."""
    if not db.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name='approvals'").fetchone():
        return []
    return db.execute("SELECT task,file,rev,sha256 FROM approvals WHERE project=? AND session=? ORDER BY task,file", scope).fetchall()


def missing(db, key, revision):
    """Files whose approval does not cover this task at ``revision``: never given, given for another one, or changed since."""
    return [file for task, file, rev, sha in _rows(db, key[:2])
            if task == key[2] and (rev != revision - 1 or sha is None or _digest(key[0], file) != sha)]


def _list(needs):
    """``file, file pour task ; ...`` for the reminder text."""
    return " ; ".join(f"{', '.join(files)} pour {task}" for task, files in needs.items())


def notice(db, scope):
    """Reminder text on declared approvals, or an empty string: what a waiting task still needs from a person, and which
    approval arrived for a ready task.

    Read-only. An arrival is announced only while the task is ready at the approved revision and every declared file still
    has the approved content. A file that changed or vanished since is told as such; an approval of another revision is left out. It reports the ledger and grants no permission.
    """
    needs, arrived, changed, files = {}, {}, {}, {}
    given = {(task, file): (rev, sha) for task, file, rev, sha in _rows(db, scope)}
    for task, file, _rev, _sha in _rows(db, scope):
        files.setdefault(task, []).append(file)
    for task, declared in files.items():
        row = db.execute("SELECT rev,state FROM tasks WHERE project=? AND session=? AND task=?", (*scope, task)).fetchone()
        if row is not None and row[1] == "human":
            absent = missing(db, (*scope, task), row[0] + 1)
            if absent:
                needs[task] = absent
        elif row is not None and row[1] == "ready" and not missing(db, (*scope, task), row[0]):
            arrived[task] = declared
        elif row is not None and row[1] == "ready":
            lost = [f for f in declared if given[task, f][0] == row[0] - 1 and given[task, f][1] is not None and _digest(scope[0], f) != given[task, f][1]]
            if lost:
                changed[task] = lost
    text = ""
    if arrived:
        text += (" Accord reçu et enregistré : " + _list(arrived)
                 + ". Le fichier est dans le dossier du projet : lis-le avant de commencer.")
    if changed:
        text += (" Accord modifié ou disparu depuis son enregistrement : " + _list(changed)
                 + ". Ce qui est dans le projet n’est plus ce que la personne a approuvé : ne t’appuie pas dessus, ne le réécris pas, et signale-le.")
    if needs:
        text += (" Accord attendu d’une personne : " + _list(needs)
                 + ". Ne l’écris pas toi-même et ne fais pas ce travail sans lui : dis que tu l’attends.")
    return text


def protected(db, scope):
    """Every declared approval file of this project and session, given or not: no agent may write one."""
    return sorted({file for _task, file, _rev, _sha in _rows(db, scope)})


def require(db, key, revision, file, evidence):
    """Declare that the task needs this file from a person, and record the task as waiting, in one transaction.

    ``key`` is (project, session, task); ``revision`` must be newer than the recorded one. Declaring a file again drops its
    earlier approval. Raises ValueError on a bad path, stale revision or invalid input, and changes nothing then.
    """
    from reprise import store
    file = _name(file)
    with db:
        db.execute("BEGIN IMMEDIATE")
        db.execute("CREATE TABLE IF NOT EXISTS approvals (project TEXT NOT NULL, session TEXT NOT NULL, task TEXT NOT NULL, "
                   "file TEXT NOT NULL, rev INTEGER, sha256 TEXT, evidence TEXT, PRIMARY KEY(project,session,task,file))")
        store(db, *key, revision, "human", evidence, fresh=True)
        db.execute("INSERT OR REPLACE INTO approvals VALUES (?,?,?,?,NULL,NULL,NULL)", (*key, file))


def approve(db, key, revision, file, sha256, evidence):
    """Record a person's approval of the exact content they read, for a task waiting at ``revision``.

    It does not make the task ready: the operator still records that, at the next revision. Raises ValueError when the
    file was not declared, is absent or differs from ``sha256``, or when the task is not waiting at that revision.
    """
    if not isinstance(evidence, str) or not evidence.strip():
        raise ValueError("a reference to the person's decision is required")
    with db:
        db.execute("BEGIN IMMEDIATE")
        if file not in [f for task, f, _rev, _sha in _rows(db, key[:2]) if task == key[2]]:
            raise ValueError("this approval was never declared for this task")
        if db.execute("SELECT rev,state FROM tasks WHERE project=? AND session=? AND task=?", key).fetchone() != (revision, "human"):
            raise ValueError("the task is not waiting for a person at this revision")
        found = _digest(key[0], file)
        if found is None or found != sha256:
            raise ValueError("the file is absent or is not the content that was read")
        db.execute("UPDATE approvals SET rev=?,sha256=?,evidence=? WHERE project=? AND session=? AND task=? AND file=?",
                   (revision, found, evidence, *key, file))


def main():
    """Command line. Exit 0 done, 1 refused with its reason, 2 bad usage. The project is the current directory."""
    os.umask(0o077)
    parser = argparse.ArgumentParser(description="Approvals a task needs from a person.", allow_abbrev=False)
    actions = parser.add_subparsers(dest="action", required=True)
    for name in ("require", "approve", "show"):
        cmd = actions.add_parser(name, allow_abbrev=False)
        cmd.add_argument("--session", required=True)
        if name != "show":
            for field in ("task", "file", "evidence") + (("sha256",) if name == "approve" else ()):
                cmd.add_argument("--" + field, required=True)
            cmd.add_argument("--revision", required=True, type=int)
    a = parser.parse_args()
    from reprise import connect, state_path
    project = str(Path.cwd().resolve())
    try:
        with closing(connect(state_path())) as db:
            if a.action == "show":
                print(json.dumps([{"task": t, "file": f, "approved_revision": r} for t, f, r, _sha in _rows(db, (project, a.session))],
                                 ensure_ascii=False))
            elif a.action == "require":
                require(db, (project, a.session, a.task), a.revision, a.file, a.evidence)
            else:
                approve(db, (project, a.session, a.task), a.revision, a.file, a.sha256, a.evidence)
    except (OSError, sqlite3.Error, ValueError) as error:
        parser.exit(1, f"approvals: {error}. Nothing was recorded.\n")


if __name__ == "__main__":
    main()
