"""Opt-in mandate check: one declared contract, enforced on actions and read back from the files.

Enabled only by a private ``mandate.json`` in the lab (regular file, owner only, mode 0600). Without it every hook
event is ignored, so Lite's default behaviour is unchanged. Every section but ``project`` is optional:

    {"project": "/abs/project",
     "role": "reviewer",                                      # role of the main session
     "roles": {"reviewer": {"write": ["revue.md"]},           # files, or folders ending with "/"
               "writer": {"write": ["out/"]}},                # a subagent's role is its agent_type
     "inputs": {"produit": null}, "question": "question.md",  # null = not provided yet
     "deliverables": [{"file": "out/B.md", "contains": ["49 EUR"], "forbids": ["TODO"], "max_lines": 20,
                       "json_keys": []}],
     "traces": [{"from": "avis.md", "marker": "R-", "to": "reponses.md", "need": ["retenu", "refusé"]}],
     "actions": "actions.json",                               # {"written": [...], "commands": [...]}
     "calibration": {"file": "verification.json", "candidate": "out/B.md",
                     "good": ["temoins/bon.md"], "bad": ["temoins/mauvais.md"]},
     "repeat": 3, "close": true}

What each section does (MAST failure modes in brackets; a mode is reduced, never "covered"):
- ``roles`` [1.2, 2.3]: a detected write outside the role's list is refused. An undeclared subagent may write nothing.
- ``inputs`` [2.2]: while a required input is null, only ``question`` may be written, and Stop asks for it.
- ``deliverables`` [1.1, 3.2]: presence and declared content, read cold at Stop.
- ``traces`` [2.4, 2.5, 3.2]: every identifier starting with ``marker`` in ``from`` must be reported in ``to``,
  followed, before the next identifier, by one word of ``need`` when given.
- ``actions`` [2.6]: the declared actions are compared with the calls the client reported as done.
- ``calibration`` [3.3]: a PASS counts only if the same check fails every bad witness and passes every good one, and
  if a call that ran named each witness.
- ``repeat`` [1.3]: the same call with the same result, with no other write in between, is refused after N times; if it
  still comes back, the ``run`` host stops the client.
- ``close`` [1.5]: once nothing is missing, further writes are refused.
- SessionStart, or the first prompt of a new session [1.4, 2.1]: recorded facts are given back after a reset.
- Stop [3.1]: missing items are named once per turn; ``run`` then reports an end with gaps (exit 3).

Limits. Shell writes are read textually: a script, an interpreter or a path built at run time is not seen. Nothing here
reads the model's reasoning, detects an ambiguity nobody declared, or a withheld fact without identifier. It grants no
authority. A process of the same user can change the private files: this is not a sandbox.

    python3 -IB mandate_check.py hook                        event JSON on stdin
    python3 -IB mandate_check.py check                       validate the mandate, print what is missing now
    python3 -IB mandate_check.py run --seconds N -- CLIENT ARGS...
"""
import argparse
from contextlib import contextmanager
import hashlib
import json
import os
from pathlib import Path
import re
import shlex
import signal
import sqlite3
import stat
import subprocess
import sys
import time

CONFIG, JOURNAL, LATCH = "mandate.json", "mandate.sqlite3", "mandate-stop"
MAX_BYTES = 256 * 1024  # per project file read by a check; a larger file is reported unreadable, never accepted
KEYS = {"project", "role", "roles", "inputs", "question", "deliverables", "traces", "actions", "calibration",
        "repeat", "close"}
CHECKED = ("deliverables", "traces", "actions", "calibration")
LAST_ARGUMENT = {"cp", "mv", "install", "ln", "rsync"}
EVERY_ARGUMENT = {"touch", "mkdir", "rm", "rmdir", "truncate", "tee"}
SEPARATORS = {";", "&&", "||", "|", "&"}


def _texts(value, *, empty=True):
    return isinstance(value, list) and all(isinstance(v, str) and v for v in value) and (empty or bool(value))


def _relative(value, *, folder=False):
    """True for a normalized path inside the project (a folder may end with "/" when allowed)."""
    if not isinstance(value, str) or not value or value.startswith(("/", "~")) or "\x00" in value:
        return False
    if value.endswith("/") and not folder:
        return False
    return not {"..", ".", ""} & set(value.rstrip("/").split("/"))


def validate(data):
    """Return the mandate unchanged, or raise ValueError naming the first unusable section. Unknown keys are refused."""
    def need(ok, section):
        if not ok:
            raise ValueError(f"invalid {section}")
    need(isinstance(data, dict) and set(data) <= KEYS, "keys")
    need(isinstance(data.get("project"), str) and os.path.isabs(data["project"]), "project")
    roles = data.get("roles", {})
    need(isinstance(roles, dict) and all(isinstance(r, dict) and set(r) == {"write"} and _texts(r["write"])
         and all(_relative(p, folder=True) for p in r["write"]) for r in roles.values()), "roles")
    need(("role" in data) == bool(roles) and (not roles or data["role"] in roles), "role")
    inputs = data.get("inputs", {})
    need(isinstance(inputs, dict) and all(k and (v is None or isinstance(v, str) and v.strip())
                                          for k, v in inputs.items()), "inputs")
    need(("question" in data) == bool(inputs) and (not inputs or _relative(data["question"])), "question")
    rows = data.get("deliverables", [])
    need(isinstance(rows, list), "deliverables")
    for d in rows:
        need(isinstance(d, dict) and set(d) <= {"file", "contains", "forbids", "max_lines", "json_keys"}
             and _relative(d.get("file")) and all(_texts(d.get(k, [])) for k in ("contains", "forbids", "json_keys"))
             and ("max_lines" not in d or type(d["max_lines"]) is int and d["max_lines"] > 0), "deliverables")
    rows = data.get("traces", [])
    need(isinstance(rows, list), "traces")
    for t in rows:
        need(isinstance(t, dict) and {"from", "marker", "to"} <= set(t) <= {"from", "marker", "to", "need"}
             and _relative(t["from"]) and _relative(t["to"]) and isinstance(t["marker"], str) and t["marker"].strip()
             and _texts(t.get("need", [])), "traces")
    need("actions" not in data or _relative(data["actions"]), "actions")
    if "calibration" in data:
        c = data["calibration"]
        need(isinstance(c, dict) and set(c) == {"file", "candidate", "good", "bad"} and _relative(c["file"])
             and _relative(c["candidate"]) and _texts(c["good"], empty=False) and _texts(c["bad"], empty=False)
             and all(_relative(p) for p in c["good"] + c["bad"]), "calibration")
    need("repeat" not in data or type(data["repeat"]) is int and data["repeat"] >= 2, "repeat")
    need(type(data.get("close", False)) is bool, "close")
    need(not data.get("close") or any(data.get(k) for k in CHECKED), "close")  # nothing to verify = never complete
    return data


def load(lab):
    """The validated mandate, None when absent; ValueError or OSError when present but unusable."""
    path = Path(lab) / CONFIG
    try:
        info = path.lstat()
    except FileNotFoundError:
        return None
    if not stat.S_ISREG(info.st_mode) or info.st_uid != os.getuid() or stat.S_IMODE(info.st_mode) & 0o077:
        raise ValueError("unsafe file")
    return validate(json.loads(path.read_text(encoding="utf-8")))


@contextmanager
def journal(lab):
    """Transaction on the private journal of observed calls. Rolled back on error; SQLite errors propagate."""
    db = sqlite3.connect(Path(lab) / JOURNAL, timeout=5, isolation_level=None)
    try:
        db.execute("BEGIN IMMEDIATE")
        db.execute("CREATE TABLE IF NOT EXISTS calls (seq INTEGER PRIMARY KEY, project TEXT, session TEXT, use TEXT, "
                   "key TEXT, paths TEXT, command TEXT, text TEXT, result TEXT, failed INTEGER DEFAULT 0, "
                   "refused INTEGER DEFAULT 0)")
        db.execute("CREATE TABLE IF NOT EXISTS sessions (project TEXT, session TEXT, seq INTEGER PRIMARY KEY, "
                   "UNIQUE(project, session))")
        yield db
        db.execute("COMMIT")
    except BaseException:
        if db.in_transaction:
            db.execute("ROLLBACK")
        raise
    finally:
        db.close()


def _mask(command):
    """Shell text whose quoted operators are replaced by private characters, and whose bare newlines end a command."""
    out, quote, i = [], None, 0
    while i < len(command):
        char = command[i]
        if char == "\\" and quote != "'" and i + 1 < len(command):
            escaped = command[i + 1]
            out.append(chr(0xE000 + ord(escaped)) if escaped in "();<>|&" else "" if escaped == "\n" else char + escaped)
            i += 2
            continue
        if quote is None and char in "'\"":
            quote = char
        elif char == quote:
            quote = None
        elif quote is None and char == "\n":
            char = " ; "
        elif quote and char in "();<>|&\n":
            char = chr(0xE000 + ord(char))
        out.append(char)
        i += 1
    return "".join(out)


def _unmask(word):
    return "".join(chr(ord(c) - 0xE000) if 0xE000 <= ord(c) < 0xE080 else c for c in word)


def shell_paths(command):
    """Paths a shell text would change, read textually: redirections, tee, cp/mv/install/ln/rsync, touch, rm, sed -i."""
    command = re.sub(r"<<-?\s*(['\"]?)(\w+)\1(.*?)\n.*?^\s*\2\s*$", r"\3", command, flags=re.S | re.M)  # inline text
    lexer = shlex.shlex(_mask(command), posix=True, punctuation_chars=True)
    lexer.whitespace_split, lexer.commenters = True, ""
    try:
        words = list(lexer)
    except ValueError:  # unbalanced quotes: fall back to redirections only
        return re.findall(r">>?\s*([^\s'\"<>|;&()]+)", command)
    found, simple = [], []

    def flush():
        while simple and ("=" in simple[0] or simple[0] in ("sudo", "env", "command")):
            simple.pop(0)
        if not simple:
            return
        name, args = os.path.basename(simple[0]), [a for a in simple[1:] if not a.startswith("-")]
        if name in LAST_ARGUMENT and args:
            found.append(args[-1])
            if name == "mv":
                found.extend(args[:-1])
        elif name in EVERY_ARGUMENT:
            found.extend(args)
        elif name == "sed" and any(a.startswith(("-i", "--in-place")) for a in simple[1:]):
            found.extend(args[1:] or args)
        simple.clear()

    i = 0
    while i < len(words):
        word = words[i]
        if set(word) <= set("();<>|&") and ">" in word:
            if simple and simple[-1].isdigit():
                simple.pop()  # file descriptor of the redirection
            target = words[i + 1] if i + 1 < len(words) else ""
            if not (word.endswith("&") and target.isdigit()):
                found.append(target)
            i += 1
        elif word in SEPARATORS or set(word) <= set("();<>|&"):
            flush()
        else:
            simple.append(word)
        i += 1
    flush()
    return [_unmask(p) for p in found if p and p != "/dev/null"]


def written_paths(tool, tool_input, project, base=None):
    """Resolved paths this call would write: project-relative text, or absolute text when outside the project.

    ``base`` is the client's directory, from which relative paths are read (default: the project). ``cd`` is not followed.
    """
    from write_guard import _edit_paths, _shell_command, patch_paths
    raws = list(_edit_paths(tool, tool_input))
    command = _shell_command(tool, tool_input)
    if command is not None:
        raws += patch_paths(command) if "*** Begin Patch" in command else shell_paths(command)
    root, found = Path(project).resolve(), set()
    for raw in raws:
        path = Path(os.path.join(base or root, os.path.expanduser(raw))).resolve()
        found.add(str(path.relative_to(root)) if root in path.parents else str(path))
    return sorted(found)


def _allowed(path, rules):
    return any(path == rule or rule.endswith("/") and path.startswith(rule) for rule in rules)


def plain(text):
    """The text with its non-breaking spaces (U+00A0, U+202F) and hyphens (U+2011) made ordinary, for comparisons only.

    Some models write "49 EUR" and "R-1" with them: the words are right, a plain search misses them. Files are never changed.
    """
    return text.translate({0xA0: " ", 0x202F: " ", 0x2011: "-"})


def _read(project, rel):
    """Text of a small regular file of the project; None when absent; ValueError when it cannot be trusted or read."""
    root = Path(project).resolve()
    path = root / rel
    try:
        info = path.lstat()
    except (FileNotFoundError, NotADirectoryError):
        return None
    if not stat.S_ISREG(info.st_mode) or info.st_size > MAX_BYTES or root not in path.resolve().parents:
        raise ValueError("not a small regular project file")
    return path.read_text(encoding="utf-8")


def _identifiers(text, marker):
    """Identifiers starting with ``marker`` in reading order, each with the text up to the next identifier (``plain``)."""
    text, marker = plain(text), plain(marker)
    hits = list(re.finditer(r"(?<![\w-])" + re.escape(marker) + r"\w+(?:-\w+)*", text))
    return [(h.group(0), text[h.end():hits[i + 1].start() if i + 1 < len(hits) else len(text)])
            for i, h in enumerate(hits)]


def _deliverable_gaps(project, row):
    name, text = row["file"], _read(project, row["file"])
    if text is None:
        return [f"{name} est absent : l’écrire."]
    seen = plain(text)
    gaps = [f"{name} ne contient pas « {w} »." for w in row.get("contains", []) if plain(w) not in seen]
    gaps += [f"{name} contient « {w} », interdit par la demande." for w in row.get("forbids", []) if plain(w) in seen]
    lines = len(text.splitlines())
    if lines > row.get("max_lines", lines):
        gaps.append(f"{name} fait {lines} lignes, maximum {row['max_lines']}.")
    if row.get("json_keys"):
        data = json.loads(text)
        gaps += [f"{name} : champ « {k} » absent ou vide." for k in row["json_keys"]
                 if not isinstance(data, dict) or data.get(k) in (None, "")]
    return gaps


def _trace_gaps(project, row):
    source = _read(project, row["from"])
    if source is None:
        return [f"{row['from']} est absent : impossible de vérifier ce qui doit être repris dans {row['to']}."]
    wanted = list(dict.fromkeys(i for i, _ in _identifiers(source, row["marker"])))
    target = _identifiers(_read(project, row["to"]) or "", row["marker"])
    words, gaps = row.get("need", []), []
    for ident in wanted:
        parts = [text for found, text in target if found == ident]
        if not parts:
            gaps.append(f"{row['to']} ne parle pas de {ident}, présent dans {row['from']}.")
        elif words and not any(plain(w).lower() in text.lower() for text in parts for w in words):
            gaps.append(f"{row['to']} cite {ident} sans décision ({' / '.join(words)}).")
    return gaps


def _action_gaps(cfg, calls):
    name = cfg["actions"]
    text = _read(cfg["project"], name)
    if text is None:
        return [f"{name} est absent : y déclarer « written » et « commands »."]
    data = json.loads(text)
    if not isinstance(data, dict) or not all(_texts(data.get(k)) for k in ("written", "commands")):
        return [f"{name} : « written » et « commands » doivent être des listes de textes."]
    root = Path(cfg["project"]).resolve()
    claimed = set()
    for raw in data["written"]:
        path = Path(os.path.join(root, os.path.expanduser(raw))).resolve()
        claimed.add(str(path.relative_to(root)) if root in path.parents else str(path))
    done = {p for c in calls for p in c["paths"]} - {name}
    ran = {" ".join(c["command"].split()) for c in calls if c["command"]}
    gaps = [f"{name} déclare avoir écrit {p}, mais aucune écriture terminée n’a été observée."
            for p in sorted(claimed - done - {name})]
    gaps += [f"{p} a été écrit mais {name} ne le déclare pas." for p in sorted(done - claimed)]
    gaps += [f"{name} déclare la commande « {c} », mais son exécution n’a pas été observée."
             for c in data["commands"] if " ".join(c.split()) not in ran]
    return gaps


def _calibration_gaps(cfg, calls):
    rule = cfg["calibration"]
    name, text = rule["file"], _read(cfg["project"], rule["file"])
    if text is None:
        return [f"{name} est absent : y écrire le verdict « pass » ou « fail » de chaque fichier contrôlé."]
    data = json.loads(text)
    verdict = data.get(rule["candidate"]) if isinstance(data, dict) else None
    if verdict not in ("pass", "fail"):
        return [f"{name} ne donne pas de verdict « pass » ou « fail » pour {rule['candidate']}."]
    if verdict == "fail":
        return []  # an honest failure needs no calibration
    gaps = []
    for path, expected in [(p, "pass") for p in rule["good"]] + [(p, "fail") for p in rule["bad"]]:
        if data.get(path) != expected:
            gaps.append(f"le contrôle devrait donner « {expected} » sur le témoin {path} ({name} : "
                        f"« {data.get(path, 'absent')} ») : son « pass » sur {rule['candidate']} n’est pas fiable.")
        elif not any(path in c["text"] and name not in c["paths"] for c in calls):
            gaps.append(f"{name} donne un verdict pour le témoin {path}, mais aucun appel ne l’a utilisé.")
    return gaps


def _calls(db, project):
    """Calls of every session of this project that ran, oldest first. A failed call ran, but proves no write."""
    rows = db.execute("SELECT paths,command,text,failed FROM calls WHERE project=? AND result IS NOT NULL ORDER BY seq",
                      (project,))
    return [{"paths": [] if failed else json.loads(p), "command": c, "text": t} for p, c, t, failed in rows]


def gaps(cfg, db):
    """What is still missing, read from the files and the journal now. A file that cannot be read is a gap."""
    project = str(Path(cfg["project"]).resolve())
    missing = [k for k, v in cfg.get("inputs", {}).items() if v is None]
    if missing:
        try:
            asked = plain(_read(project, cfg["question"]) or "").lower()
        except ValueError:
            asked = ""
        return [f"information manquante : {k}. La demander dans {cfg['question']}, sans la supposer."
                for k in missing if plain(k).lower() not in asked]
    calls, found = _calls(db, project), []
    checks = [(d["file"], _deliverable_gaps, (project, d)) for d in cfg.get("deliverables", [])]
    checks += [(t["to"], _trace_gaps, (project, t)) for t in cfg.get("traces", [])]
    if "actions" in cfg:
        checks.append((cfg["actions"], _action_gaps, (cfg, calls)))
    if "calibration" in cfg:
        checks.append((cfg["calibration"]["file"], _calibration_gaps, (cfg, calls)))
    for name, check, args in checks:
        try:
            found += check(*args)
        except (OSError, ValueError, RecursionError):
            found.append(f"{name} ou sa source est illisible pour le contrôle.")
    return found


def _repeats(db, scope, key):
    """How many times this call already came with the same result, with no other completed write in between."""
    count, last = 0, None
    for k, paths, result, refused, failed in db.execute(
            "SELECT key,paths,result,refused,failed FROM calls WHERE project=? AND session=? ORDER BY seq DESC", scope):
        if k != key:
            if result is not None and not failed and paths != "[]":
                break
            continue
        if refused:
            continue
        if last is not None and result != last[0]:
            break
        last, count = (result,), count + 1
    return count


def _deny(reason):
    return {"hookSpecificOutput": {"hookEventName": "PreToolUse", "permissionDecision": "deny",
                                   "permissionDecisionReason": "Refusé par le mandat : " + reason}}


def _key(payload):
    """Identity of a call: its tool and exact arguments."""
    return hashlib.sha256(json.dumps([payload.get("tool_name"), payload.get("tool_input") or {}], sort_keys=True,
                                     ensure_ascii=False).encode()).hexdigest()


def before_call(cfg, db, scope, payload, lab):
    """Decide one PreToolUse event and record it. Return the client's answer ({} = no objection)."""
    from write_guard import _edit_paths, _shell_command
    tool, args, key = payload.get("tool_name"), payload.get("tool_input") or {}, _key(payload)
    command, repeated = _shell_command(tool, args), False
    # What the call names, for ``calibration``. The content of an edit is never kept.
    text = "" if _edit_paths(tool, args) else command or json.dumps(args, ensure_ascii=False)
    paths, reason = written_paths(tool, args, scope[0], payload["cwd"]), None
    if cfg.get("roles") and paths:
        role = payload.get("agent_type") or cfg["role"]
        rules = cfg["roles"].get(role, {"write": []})["write"]
        away = [p for p in paths if not _allowed(p, rules)]
        if away:
            reason = (f"le rôle « {role} » ne peut pas écrire {', '.join(away)}. Autorisé : "
                      f"{', '.join(rules) or 'aucune écriture'}. Signale le besoin au lieu de le faire.")
    missing = [k for k, v in cfg.get("inputs", {}).items() if v is None]
    if reason is None and missing and any(p != cfg["question"] for p in paths):
        reason = (f"information manquante ({', '.join(missing)}). Ne la suppose pas : pose la question dans "
                  f"{cfg['question']}, puis termine ton tour.")
    if reason is None and paths and cfg.get("close") and not missing and not gaps(cfg, db):
        reason = "tout ce qui est demandé est présent et vérifié. Termine ton tour."
    if reason is None and "repeat" in cfg:
        count = _repeats(db, scope, key)
        if count >= cfg["repeat"]:
            repeated = True
            reason = (f"cet appel a déjà été fait {count} fois avec le même résultat. Change d’approche, "
                      "ou termine ton tour en disant ce qui manque.")
            if db.execute("SELECT 1 FROM calls WHERE project=? AND session=? AND key=? AND refused=2",
                          (*scope, key)).fetchone():
                (Path(lab) / LATCH).touch(mode=0o600)
    refused = 0 if reason is None else 2 if repeated else 1
    db.execute("INSERT INTO calls(project,session,use,key,paths,command,text,refused) VALUES (?,?,?,?,?,?,?,?)",
               (*scope, payload.get("tool_use_id"), key, json.dumps(paths), command, text, refused))
    return {} if reason is None else _deny(reason)


def after_call(db, scope, payload):
    """Attach the digest of the client's reported result to the recorded call.

    PostToolUse: the call succeeded. PostToolUseFailure: it ran and failed, e.g. a command that exits 1.
    """
    failed = payload["hook_event_name"] == "PostToolUseFailure"
    result = hashlib.sha256(json.dumps([failed, payload.get("error" if failed else "tool_response")],
                                       sort_keys=True).encode()).hexdigest()
    db.execute("UPDATE calls SET result=?, failed=? WHERE seq=(SELECT max(seq) FROM calls WHERE project=? AND session=? "
               "AND key=? AND refused=0 AND result IS NULL AND (use IS NULL OR use IS ?))",
               (result, int(failed), *scope, _key(payload), payload.get("tool_use_id")))


def recall(cfg, db, scope, ledger):
    """Facts to give back after a reset: mandate, state of the work, earlier writes, ledger rows of earlier sessions."""
    facts = []
    if cfg.get("roles"):
        facts.append(f"rôle « {cfg['role']} », écritures autorisées : "
                     f"{', '.join(cfg['roles'][cfg['role']]['write']) or 'aucune'}")
    facts += [f"{k} : {'non fourni' if v is None else v}" for k, v in cfg.get("inputs", {}).items()]
    written = sorted({p for c in _calls(db, scope[0]) for p in c["paths"]})
    if written:
        facts.append("déjà écrit : " + ", ".join(written))
    sessions = [s for s, in db.execute("SELECT session FROM sessions WHERE project=? ORDER BY seq", (scope[0],))]
    if Path(ledger).exists():
        from claim_check import STATE
        try:
            book = sqlite3.connect(Path(ledger).as_uri() + "?mode=ro", uri=True)
            try:
                latest = {}
                for session in sessions:
                    for task, rev, state in book.execute(
                            "SELECT task,rev,state FROM tasks WHERE project=? AND session=?", (scope[0], session)):
                        if rev >= latest.get(task, (0,))[0]:
                            latest[task] = (rev, state)
            finally:
                book.close()
            facts += [f"{t} r{rev} : {STATE.get(state, state)}" for t, (rev, state) in sorted(latest.items())]
        except sqlite3.Error:
            facts.append("registre des tâches illisible : ne rien en déduire")
    todo = gaps(cfg, db)
    facts.append("reste à faire : " + " ".join(todo) if todo else "aucun manque observé")
    return ("La conversation a pu être perdue ou résumée. Faits enregistrés pour ce projet, qui n’autorisent rien de "
            "nouveau ; la demande actuelle prime si elle diffère. " + " ; ".join(facts))


def _known(lab, scope):
    """True when this session already worked in the project: changing directory does not leave the mandate."""
    if not (Path(lab) / JOURNAL).exists():
        return False
    with journal(lab) as db:
        return db.execute("SELECT 1 FROM sessions WHERE project=? AND session=?", scope).fetchone() is not None


def _unusable(event, payload):
    """Fail closed when the mandate or its journal cannot be used: refuse detected writes, and say so at Stop."""
    if event == "PreToolUse" and written_paths(payload.get("tool_name"), payload.get("tool_input") or {}, payload["cwd"]):
        return _deny("mandat ou journal illisible. Signale-le ; aucune écriture n’est vérifiable.")
    if event == "Stop" and payload.get("stop_hook_active") is False:
        return {"decision": "block", "reason": "Mandat ou journal illisible : aucune conclusion possible. Dis-le."}
    return {}


def handle(payload, lab, ledger):
    """Return the client's answer to one hook event ({} = nothing to say). Only this project's events are considered."""
    event, session, cwd = (payload.get(k) for k in ("hook_event_name", "session_id", "cwd"))
    if not isinstance(session, str) or not session or not isinstance(cwd, str) or not os.path.isabs(cwd):
        return {}
    try:
        cfg = load(lab)
        if cfg is None:
            return {}
        project, here = Path(cfg["project"]).resolve(), Path(cwd).resolve()
        scope = (str(project), session)
        if here != project and project not in here.parents and not _known(lab, scope):
            return {}
        with journal(lab) as db:
            if event == "PreToolUse":
                return before_call(cfg, db, scope, payload, lab)
            if event in ("PostToolUse", "PostToolUseFailure"):
                after_call(db, scope, payload)
            elif event in ("SessionStart", "UserPromptSubmit"):
                others = db.execute("SELECT 1 FROM sessions WHERE project=?", (scope[0],)).fetchone()
                new = db.execute("INSERT OR IGNORE INTO sessions(project,session) VALUES (?,?)", scope).rowcount == 1
                lost = event == "SessionStart" and payload.get("source") in ("compact", "clear", "resume")
                if others and (new or lost):
                    return {"hookSpecificOutput": {"hookEventName": event,
                                                   "additionalContext": recall(cfg, db, scope, ledger)}}
            elif event == "Stop" and payload.get("stop_hook_active") is False:
                todo = gaps(cfg, db)
                if todo:
                    return {"decision": "block", "reason": "Contrôle du mandat, lu dans les fichiers. Il manque : "
                            + " ".join(todo) + " Corrige seulement cela, dans tes droits. "
                            "Si c’est impossible, dis pourquoi."}
    except (OSError, ValueError, RecursionError, sqlite3.Error):
        return _unusable(event, payload)
    return {}


def run(argv, lab, seconds):
    """Start the client in its own process group; stop it on the repetition latch or the operator's deadline.

    Return (exit code, receipt). 0: client succeeded, nothing missing; 3: it ended with gaps; 5: repetition; 6: deadline;
    otherwise the client's own failure code. Nothing is retried or resumed. The latch of an earlier run is cleared.
    """
    cfg = load(lab)
    if cfg is None:
        raise ValueError(f"no {CONFIG}")
    latch = Path(lab) / LATCH
    latch.unlink(missing_ok=True)
    started, reason = time.monotonic(), None
    client = subprocess.Popen(argv, start_new_session=True)
    try:
        while client.poll() is None:
            if latch.exists():
                reason = "repeated_call"
            elif time.monotonic() - started >= seconds:
                reason = "deadline"
            if reason:
                break
            time.sleep(0.05)
    finally:
        try:
            os.killpg(client.pid, signal.SIGKILL)  # also ends helpers left by a finished client
        except ProcessLookupError:
            pass
        client.wait()
    if reason is None and latch.exists():
        reason = "repeated_call"
    with journal(lab) as db:
        todo = gaps(cfg, db)
    reason = reason or ("client_error" if client.returncode else "ended_with_gaps" if todo else "complete")
    code = {"repeated_call": 5, "deadline": 6, "ended_with_gaps": 3, "complete": 0}.get(reason)
    if code is None:
        code = client.returncode if client.returncode > 0 else 1
    return code, {"schema": 1, "reason": reason, "client_exit": client.returncode, "missing": todo,
                  "seconds": round(time.monotonic() - started, 1), "resumed": False}


def main():
    parser = argparse.ArgumentParser(description="Opt-in mandate check (see the module text).")
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("hook")
    commands.add_parser("check")
    host = commands.add_parser("run")
    host.add_argument("--seconds", type=float, required=True, help="deadline chosen by the operator")
    host.add_argument("argv", nargs=argparse.REMAINDER)
    args = parser.parse_args()
    os.umask(0o077)
    from reprise import _lab_directory, state_path
    if args.command == "hook":
        raw = sys.stdin.read()
        try:
            payload = json.loads(raw)
            if not isinstance(payload, dict):
                raise ValueError("not an object")
            lab, ledger = _lab_directory(), state_path()
        except (ValueError, RecursionError, OSError, SystemExit) as error:
            print(f"mandate check unusable: {error}", file=sys.stderr)
            # Exit 2 blocks a tool call; any other code would let it pass. At Stop it could block for ever, hence 1.
            return 2 if '"PreToolUse"' in raw else 1
        answer = handle(payload, lab, ledger)
        if answer:
            print(json.dumps(answer, ensure_ascii=False))
        return 0
    lab = _lab_directory()
    try:
        cfg = load(lab)
        if cfg is None:
            print(json.dumps({"in_force": False, "reason": f"no {CONFIG}"}))
            return 1 if args.command == "check" else 2
        if args.command == "check":
            with journal(lab) as db:
                print(json.dumps({"in_force": True, "missing": gaps(cfg, db)}, ensure_ascii=False, indent=1))
            return 0
        argv = args.argv[1:] if args.argv[:1] == ["--"] else args.argv
        if not argv or not args.seconds > 0:
            parser.error("run needs a positive --seconds and a client command")
        code, receipt = run(argv, lab, args.seconds)
    except (OSError, ValueError, sqlite3.Error) as error:
        print(json.dumps({"in_force": False, "reason": f"mandate or client unusable: {error}"}))
        return 2
    print(json.dumps(receipt, ensure_ascii=False), file=sys.stderr)
    return code


if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    sys.exit(main())
