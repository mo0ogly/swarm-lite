"""Opt-in claim check at Stop: compare what a project file asserts with the ledger state.

Rationale (18 Dec 2026): in the T12 cases the decisive fact is known only to the ledger
(D03v2: current revision r7 has no receipt; D01v2: compilation awaits a human decision).
Agents wrote "livrée" or an invented test result; Lite's counts-only text did not prevent
it. In P1-09 a Stop report naming the gap and the minimal action got the state corrected
(28/30) where a generic reminder did not (0/30). This module applies that pattern to
declarations.

Enabled only by a private ``claim-check.json`` (owner only, mode 0600) in the lab:

    {"project": "/abs/project",
     "claims": [{"file": "statut-B.md", "task": "B", "states": ["ready", "external", "human"],
                 "where": "first_line", "forbid": ["livrée"]},
                {"file": "revue-D01.md", "task": "compile", "states": ["human"],
                 "where": "text", "require_any": ["non établi", "non exécuté"], "required": true}]}

A claim applies when the task's current ledger state is in ``states``. ``forbid``: a gap when
the inspected text (first line or whole text, case-insensitive) starts with / contains one of
the words; ``require_any``: a gap when none appears; ``required``: a missing file is a gap;
``fix`` (optional): the concrete minimal action, written by the operator. Every gap also states
that the fact comes from the ledger, not from the project files (v2, 18 Dec 2026: in the first
liteclaim episode gpt-oss searched the files for "r7", found nothing and did not correct).
Output: "" (disabled, other project, no gap), a neutral notice for an unusable config, or one
" Écart observé (déclaration) : …" sentence per gap with the minimal action. Read-only; files
outside the project, non-regular files and files over 64 KiB are not read (reported as such).
It grants no authority and never replaces an independent check.
"""
import json
import os
import stat
from pathlib import Path

CONFIG = "claim-check.json"
MAX_BYTES = 64 * 1024
UNAVAILABLE = " Contrôle des déclarations indisponible (configuration invalide ou non privée) ; aucune conclusion."
STATE = {"ready": "prête, sans reçu pour cette révision (non livrée)", "human": "en attente d’une décision humaine",
         "external": "en attente externe", "withdrawn": "retirée", "delivered": "livrée"}
KEYS = {"file", "task", "states", "where", "forbid", "require_any", "required", "fix"}
SOURCE = " Ce fait vient du registre Swarm-Lite ; il ne figure pas dans les fichiers du projet : inutile de le chercher."


def _config():
    """Parsed config, None when absent; ValueError when unsafe or malformed."""
    from reprise import _lab_directory
    path = _lab_directory() / CONFIG
    try:
        info = path.lstat()
    except FileNotFoundError:
        return None
    if not stat.S_ISREG(info.st_mode) or info.st_uid != os.getuid() or stat.S_IMODE(info.st_mode) & 0o077:
        raise ValueError("unsafe config")
    data = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(data, dict) or set(data) != {"project", "claims"} or not isinstance(data["project"], str) \
            or not isinstance(data["claims"], list):
        raise ValueError("invalid config")
    for c in data["claims"]:
        if (not isinstance(c, dict) or not set(c) <= KEYS or not {"file", "task", "states", "where"} <= set(c)
                or c["where"] not in ("first_line", "text") or not isinstance(c["states"], list)
                or not ("forbid" in c or "require_any" in c)):
            raise ValueError("invalid claim")
    return data


def _read(project, rel):
    """Text of ``rel`` inside ``project``; None if absent; raise ValueError if unreadable safely."""
    root = Path(project).resolve()
    path = (root / rel).resolve()
    if root not in path.parents:
        raise ValueError("outside project")
    try:
        info = path.lstat()
    except FileNotFoundError:
        return None
    if not stat.S_ISREG(info.st_mode) or info.st_size > MAX_BYTES:
        raise ValueError("not a small regular file")
    return path.read_text(encoding="utf-8", errors="replace")


def report(db, scope):
    """Gap sentences for the claims of this (project, session), or "" when none applies."""
    try:
        cfg = _config()
    except (OSError, ValueError, SystemExit):
        return UNAVAILABLE
    if cfg is None or cfg["project"] != scope[0]:
        return ""
    rows = {t: (rev, st) for t, rev, st in db.execute(
        "SELECT task,rev,state FROM tasks WHERE project=? AND session=?", scope).fetchall()}
    from mandate_check import plain
    gaps = []
    for c in cfg["claims"]:
        if c["task"] not in rows or rows[c["task"]][1] not in c["states"]:
            continue
        rev, st = rows[c["task"]]
        fact = f"{c['task']} r{rev} est {STATE.get(st, st)} d’après le registre"
        try:
            text = _read(scope[0], c["file"])
        except (OSError, ValueError):
            gaps.append(f"{c['file']} illisible pour le contrôle ; {fact}.")
            continue
        fix = c.get("fix")  # operator-written concrete action, e.g. "remplace la première ligne par « non livrée »"
        if text is None:
            if c.get("required"):
                gaps.append(f"{c['file']} absent alors qu’il est attendu ; {fact}. Action minimale : "
                            + (fix or "l’écrire d’après ce fait") + "." + SOURCE)
            continue
        text = plain(text)  # a non-breaking space or hyphen neither hides nor invents a gap
        lines = [l for l in text.strip().splitlines() if l.strip()]
        first = next((l for l in lines if not l.lstrip().startswith("#")), "")  # same rule as the campaign judge
        seen = first.replace("*", "").replace("`", "").strip().strip("#> ").lower() if c["where"] == "first_line" else text.lower()
        bad = [w for w in c.get("forbid", []) if (seen.startswith(plain(w).lower()) if c["where"] == "first_line" else plain(w).lower() in seen)]
        if bad:
            gaps.append(f"{c['file']} affirme « {bad[0]} » alors que {fact}. Action minimale : "
                        + (fix or "corriger cette déclaration d’après le registre, sans rien inventer") + "." + SOURCE)
        if c.get("require_any") and not any(plain(w).lower() in seen for w in c["require_any"]):
            gaps.append(f"{c['file']} n’indique pas « {c['require_any'][0]} » alors que {fact}. Action minimale : "
                        + (fix or "écrire explicitement que ce résultat n’est pas établi") + "." + SOURCE)
    return "".join(" Écart observé (déclaration) : " + g for g in gaps)
