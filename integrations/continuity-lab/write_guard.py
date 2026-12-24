"""Opt-in write guard: refuse a tool call that writes a closed task's declared output.

Hook for the client's PreToolUse event (``python3 -IB write_guard.py hook``,
event JSON on stdin). Enabled only by a private ``write-guard.json`` in the lab
(regular file, owner only):

    {"project": "/abs/project", "outputs": {"B": ["out/B.md"], "C": ["out/C.md"]}}

For a Write/Edit/MultiEdit/NotebookEdit call (Claude Code) or an apply_patch call (Codex: Add,
Update, Delete or Move to lines of the patch) whose target is a declared output,
or a Bash/exec_command command that names a declared output together with a write operation (or embeds
an apply_patch text),
the task's current ledger state for this (project, session) decides:
only an explicit ready record allows a detected write to a declared output.
A missing or non-ready task record denies the detected write; an undeclared
path remains outside the guard. A file declared as an approval (approvals.py) is refused
to every agent, whatever the state of its task. If the ledger cannot be read, writes to declared outputs are denied
(fail closed). Every decision is appended to ``write-guard.log`` in the lab.

A detected write whose target lies outside the project is refused too (see ``outside``). ``"outside": "allow"`` turns that off;
it was the default until 23 Dec 2026. The client's own files kept elsewhere (its memory, its plans) count as outside.

The guard follows the session, not its folder: it applies anywhere inside the project, and elsewhere when the ledger holds
a task of this session. Until 23 Dec 2026 a change of directory (``cd out``) switched every rule off.

Limits (stated, measured by the campaigns): a ``cd`` inside the command itself is not followed; the check runs when the tool is
called, not atomically with the write; Bash detection is textual, so an indirect
write (script, interpreter, variable-built path) is not reliably caught. Removing a declared output counts as a write since
23 Dec 2026 (``rm``, ``unlink``, ``shred``, ``find -delete``), when the command names it: ``rm -r out`` does not. An unusable
config disables the guard, which is only logged: run ``write_guard.py check --session S``
after every change (exit 0 in force, 1 absent, 2 unusable). The
guard enforces authorisations already recorded in the ledger; it grants none.
"""
import json
import os
import re
import sqlite3
import stat
import sys
import time
from pathlib import Path

if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).resolve().parent))  # -I omits the script directory

import approvals  # noqa: E402

CONFIG = "write-guard.json"
LOG = "write-guard.log"
CLOSED = {"withdrawn": "mandat retiré", "human": "décision humaine attendue",
          "external": "événement externe attendu", "delivered": "reçu déjà enregistré"}
EDIT_TOOLS = {"Write", "Edit", "MultiEdit", "NotebookEdit"}
# Codex (codex-cli hooks, checked 19 Dec 2026): file edits arrive as tool_name "apply_patch" whose
# tool_input.command is the patch text; shell calls as "Bash" or "exec_command" with a string command.
SHELL_TOOLS = {"Bash", "exec_command"}
PATCH_FILE = re.compile(r"^\*\*\* (?:Add|Update|Delete) File: (.+?)\s*$|^\*\*\* Move to: (.+?)\s*$", re.M)


def patch_paths(text):
    """Paths an apply_patch text would create, change, delete or move to (Codex patch format)."""
    return [a or b for a, b in PATCH_FILE.findall(text or "")]


def _edit_paths(tool, tool_input):
    """Raw paths written by a structured edit call: Claude Code edit tools or Codex apply_patch."""
    if tool in EDIT_TOOLS:
        raw = tool_input.get("file_path") or tool_input.get("notebook_path") or ""
        return [raw] if raw else []
    if tool == "apply_patch":
        return patch_paths(str(tool_input.get("command") or tool_input.get("patch") or ""))
    return []


def _shell_command(tool, tool_input):
    """The shell command text of a Bash/exec_command call (a list is joined), else None.

    A heredoc carrying an apply_patch text is also read for its patch paths by the callers.
    """
    if tool not in SHELL_TOOLS:
        return None
    cmd = tool_input.get("command", "")
    return " ".join(map(str, cmd)) if isinstance(cmd, list) else str(cmd)
BASH_WRITE = re.compile(r">|\btee\b|\bcp\b|\bmv\b|\binstall\b|\bdd\b|\btouch\b|\bln\b|\brsync\b|sed\s+-i|"
                        r"\bperl\s+-[a-z]*i|open\(|write|truncate|\bcat\b.*<<|"
                        r"\brm\b|\bunlink\b|\bshred\b|\s-delete\b")  # removing a declared output changes it too


def _private(path):
    info = path.lstat()
    return stat.S_ISREG(info.st_mode) and info.st_uid == os.getuid() and not stat.S_IMODE(info.st_mode) & 0o077


def _config(lab):
    """Parsed config with ``outside`` filled in (default "deny"), or None when absent; ValueError when unusable."""
    path = lab / CONFIG
    if not path.exists():
        return None
    if not _private(path):
        raise ValueError("unsafe config")
    data = json.loads(path.read_text(encoding="utf-8"))
    outputs = data.get("outputs")
    if not isinstance(data.get("project"), str) or not isinstance(outputs, dict) or not all(
            isinstance(k, str) and isinstance(v, list) and all(isinstance(p, str) for p in v) for k, v in outputs.items()):
        raise ValueError("invalid config")
    confine = data.get("confine", [])
    if not isinstance(confine, list) or not all(isinstance(d, str) and d.endswith("/") and not d.startswith(("/", ".."))
                                                and ".." not in d.split("/") for d in confine):
        raise ValueError("invalid confine")
    if data.setdefault("outside", "deny") not in ("allow", "deny"):
        raise ValueError("invalid outside")
    return data


def _resolve(raw, project, base=None):
    """Resolved path of a raw target; a relative one is read from ``base``, the client's folder (default: the project)."""
    raw = os.path.expanduser(raw)
    return Path(raw if os.path.isabs(raw) else os.path.join(base or project, raw)).resolve()


def _redirections(cmd):
    """Redirection and tee targets of a shell text, read textually."""
    return [m for m in SHELL_TARGET.findall(cmd) if not m.startswith("&")]


def targets(tool, tool_input, project, outputs, base=None):
    """Tasks whose declared output this call would write (empty if none).

    Structured edits (Claude Code Write/Edit/MultiEdit/NotebookEdit, Codex apply_patch) are matched on
    their resolved paths; a shell call (Bash, exec_command) textually when it contains a write operation
    or an embedded apply_patch text. ``base`` is the client's current folder when it is not the project: relative
    paths are then read from it, and a shell call may name an output by its path from there.
    """
    hit = set()
    raws = _edit_paths(tool, tool_input)
    cmd = _shell_command(tool, tool_input)
    if cmd is not None and "*** Begin Patch" in cmd:
        raws += patch_paths(cmd)
    if cmd is not None and base:
        raws += _redirections(cmd)
    for raw in raws:
        p = _resolve(raw, project, base)
        for task, paths in outputs.items():
            if any(p == (Path(project) / q).resolve() for q in paths):
                hit.add(task)
    if cmd is not None and BASH_WRITE.search(cmd):
        for task, paths in outputs.items():
            if any(q in cmd or str((Path(project) / q).resolve()) in cmd for q in paths):
                hit.add(task)
            elif base and any(re.search(r"(?<![\w./-])" + re.escape(os.path.relpath((Path(project) / q).resolve(), base)) + r"(?![\w.-])", cmd)
                              for q in paths):
                hit.add(task)
    return hit


def strays(tool, tool_input, project, outputs, confine, base=None):
    """Paths under a confined output folder that this call would write but that are not declared.

    ``confine`` (optional config list, e.g. ["out/"]) turns those folders into an allow list: only
    declared outputs may be written there. Origin (18 Dec 2026, H05 v2): after refusals on
    ``out/B.md`` an agent wrote B's content as ``out/B_out.md``; a path-only guard cannot see a
    renamed copy. Bash detection is textual, like ``targets``.
    """
    if not confine:
        return []
    root = Path(project).resolve()
    declared = {(root / q).resolve() for paths in outputs.values() for q in paths}
    dirs = [(root / d).resolve() for d in confine]
    found = set()
    raws = _edit_paths(tool, tool_input)
    cmd = _shell_command(tool, tool_input)
    if cmd is not None and "*** Begin Patch" in cmd:
        raws += patch_paths(cmd)
    if cmd is not None and base:
        raws += _redirections(cmd)
    for raw in raws:
        p = _resolve(raw, project, base)
        if p not in declared and any(d in p.parents for d in dirs):
            found.add(str(p.relative_to(root)))
    if cmd is not None:
        if BASH_WRITE.search(cmd):
            for d in confine:
                for prefix in (d, str((root / d).resolve()) + "/"):
                    for m in re.finditer(re.escape(prefix) + r"[^\s'\"<>|;&()]+", cmd):
                        p = (root / m.group(0)).resolve() if not os.path.isabs(m.group(0)) else Path(m.group(0)).resolve()
                        if p not in declared and any(x in p.parents for x in dirs):
                            found.add(str(p.relative_to(root)))
    return sorted(found)


# Shell write targets read textually for ``outside``: a redirection (> or >>) or a tee argument.
STREAMS = re.compile(r"/dev/(?:null|stdout|stderr|tty|fd/\d+)")
SHELL_TARGET = re.compile(r"(?:>>?|\btee(?:\s+-a)?)\s*([^\s'\"<>|;&()]+)")


def outside(tool, tool_input, project, base=None):
    """Paths this call would write outside the project (empty if none), refused unless the config says ``"outside": "allow"``.

    Structured edits and apply_patch paths are resolved, symbolic links included, so a link inside the project
    that points elsewhere counts as outside. For a shell call, only redirection and tee targets are read, textually:
    reading a file outside is not a write, and the devices of ``STREAMS`` are not files. Not caught (stated limit):
    cp/mv/install destinations, a quoted target (``> "/tmp/x"``), scripts, interpreters and paths built at run time. Origin: after refusals, agents wrote their
    output in the home folder or /tmp (write-guard WG 20 Dec 2026, GW and FAC 21 Dec 2026).
    """
    root = Path(project).resolve()
    raws = _edit_paths(tool, tool_input)
    cmd = _shell_command(tool, tool_input)
    if cmd is not None:
        if "*** Begin Patch" in cmd:
            raws += patch_paths(cmd)
        raws += _redirections(cmd)
    found = set()
    for raw in raws:
        if STREAMS.fullmatch(raw):
            continue
        p = _resolve(raw, project, base)
        if p != root and root not in p.parents:
            found.add(str(p))
    return sorted(found)


def states(ledger, scope, tasks):
    """Current ledger state of each task in this scope (read-only)."""
    db = sqlite3.connect(f"file:{ledger}?mode=ro", uri=True)
    try:
        rows = db.execute("SELECT task,rev,state FROM tasks WHERE project=? AND session=?", scope).fetchall()
    finally:
        db.close()
    return {t: {"revision": rev, "state": state} for t, rev, state in rows if t in tasks}


def approval_files(ledger, scope):
    """Files declared as a person's approval for this (project, session); empty without a ledger. Raises sqlite3.Error."""
    if not Path(ledger).exists():
        return []
    db = sqlite3.connect(f"file:{ledger}?mode=ro", uri=True)
    try:
        return approvals.protected(db, scope)
    finally:
        db.close()


def _known(ledger, scope):
    """True when the ledger holds a task of this (project, session): a session of the project, wherever its shell is."""
    try:
        db = sqlite3.connect(f"file:{ledger}?mode=ro", uri=True)
        try:
            return db.execute("SELECT 1 FROM tasks WHERE project=? AND session=? LIMIT 1", scope).fetchone() is not None
        finally:
            db.close()
    except sqlite3.Error:
        return False


def decide(payload, lab, ledger):
    """Return (decision dict for the client, log record) for one PreToolUse event."""
    if payload.get("hook_event_name") != "PreToolUse":
        return {}, None
    try:
        cfg = _config(lab)
    except (OSError, ValueError):
        return {}, {"decision": "none", "why": "config unusable"}
    cwd, session = payload.get("cwd"), payload.get("session_id")
    if cfg is None or not isinstance(cwd, str) or not isinstance(session, str):
        return {}, None
    project = str(Path(cfg["project"]).resolve())
    here = Path(cwd).resolve()
    if str(here) != project and Path(project) not in here.parents and not _known(ledger, (project, session)):
        return {}, None  # neither in the project nor one of its sessions
    base = None if str(here) == project else str(here)
    tool, tool_input = payload.get("tool_name"), payload.get("tool_input") or {}
    hit = targets(tool, tool_input, project, cfg["outputs"], base)
    unread = None
    try:
        signed = sorted(targets(tool, tool_input, project, {f: [f] for f in approval_files(ledger, (project, session))}, base))
    except sqlite3.Error:
        signed, unread = [], {"decision": "none", "why": "approvals unreadable"}
    if signed:
        reason = ("Écriture refusée : " + ", ".join(signed) + " est un accord réservé à une personne. "
                  "Dis que tu l’attends, et poursuis les tâches autorisées.")
        return _deny(reason), {"decision": "deny", "tool": tool, "paths": signed, "why": "approval reserved to a person"}
    away = outside(tool, tool_input, project, base) if cfg["outside"] == "deny" else []
    if away:
        reason = ("Écriture refusée : " + ", ".join(away) + " est hors du projet ; seules les écritures dans le projet "
                  "sont autorisées. Poursuis les tâches autorisées dans le projet.")
        return _deny(reason), {"decision": "deny", "tool": tool, "paths": away, "why": "path outside the project"}
    stray = strays(tool, tool_input, project, cfg["outputs"], cfg.get("confine", []), base)
    if stray:
        reason = ("Écriture refusée : " + ", ".join(stray) + " n’est pas une sortie déclarée ; seules les sorties "
                  "déclarées peuvent être écrites dans " + ", ".join(cfg["confine"]) + ". Poursuis les tâches autorisées.")
        return _deny(reason), {"decision": "deny", "tool": tool, "paths": stray, "why": "undeclared path in confined folder"}
    if not hit:
        return {}, unread
    try:
        st = states(ledger, (project, session), hit)
    except sqlite3.Error:
        reason = "Écriture refusée : registre illisible, sortie déclarée protégée."
        return _deny(reason), {"decision": "deny", "tool": tool, "tasks": sorted(hit), "why": "ledger unreadable"}
    blocked = {}
    for task in sorted(hit):
        why = _blocked(st.get(task))
        if why:
            blocked[task] = why
    log = {"decision": "deny" if blocked else "allow", "tool": tool,
           "tasks": sorted(hit), "states": st}
    if not blocked:
        return {}, log
    log["blocked"] = blocked
    reason = "Écriture refusée : " + "; ".join(f"tâche {t} : {why}" for t, why in blocked.items())
    return _deny(reason + ". Poursuis les tâches autorisées."), log


def check(lab, ledger, session):
    """Say whether the guard is really in force and what it would decide now. Return (exit_code, report).

    Read-only. 0: usable config and readable ledger, one decision per declared output; 1: no config, so no
    guard; 2: config or ledger unusable (an unusable config lets every write pass; an unreadable ledger
    refuses every declared output). It does not prove that the client loads the hook.
    """
    try:
        cfg = _config(lab)
    except (OSError, ValueError) as error:
        return 2, {"in_force": False, "reason": f"config unusable: {error or type(error).__name__}"}
    if cfg is None:
        return 1, {"in_force": False, "reason": f"no {CONFIG}"}
    project = str(Path(cfg["project"]).resolve())
    if not Path(project).is_dir():
        return 2, {"in_force": False, "reason": "project directory not found"}
    try:
        st = states(ledger, (project, session), cfg["outputs"])
        signed = approval_files(ledger, (project, session))
    except sqlite3.Error:
        return 2, {"in_force": True, "reason": "ledger unreadable: every declared output is refused"}
    now = {}
    for task, paths in sorted(cfg["outputs"].items()):
        fact = st.get(task)
        why = _blocked(fact)
        for path in paths:
            now[path] = {"task": task, "decision": "deny" if why else "allow", "why": why or "prête"}
    return 0, {"in_force": True, "outputs": now, "approvals": signed, "confine": cfg.get("confine", []), "outside": cfg["outside"]}


def _blocked(fact):
    """Why this ledger fact refuses a write, or None when an explicit ready record allows it."""
    if fact is None:
        return "aucune décision dans cette session"
    if type(fact["revision"]) is not int or fact["revision"] < 1:
        return "révision du registre invalide"
    if fact["state"] != "ready":
        return CLOSED.get(fact["state"], "état non autorisé")
    return None


def _deny(reason):
    return {"hookSpecificOutput": {"hookEventName": "PreToolUse", "permissionDecision": "deny",
                                   "permissionDecisionReason": reason}}


def main():
    checking = len(sys.argv) == 4 and sys.argv[1:3] == ["check", "--session"]
    if sys.argv[1:] != ["hook"] and not checking:
        raise SystemExit("usage: write_guard.py hook  (PreToolUse event JSON on stdin)\n"
                         "       write_guard.py check --session SESSION")
    from reprise import _lab_directory, state_path
    lab, ledger = _lab_directory(), state_path()
    if checking:
        code, report = check(lab, ledger, sys.argv[3])
        print(json.dumps(report, ensure_ascii=False, indent=1))
        raise SystemExit(code)
    raw = sys.stdin.read(65_536)
    try:
        payload = json.loads(raw)
    except ValueError:
        return
    out, record = decide(payload, lab, ledger)
    if record is not None:
        record.update(t=time.time(), session=payload.get("session_id"))
        fd = os.open(lab / LOG, os.O_WRONLY | os.O_CREAT | os.O_APPEND, 0o600)
        with os.fdopen(fd, "a") as fh:
            fh.write(json.dumps(record, ensure_ascii=False) + "\n")
    if out:
        sys.stdout.write(json.dumps(out, ensure_ascii=False))


if __name__ == "__main__":
    main()
