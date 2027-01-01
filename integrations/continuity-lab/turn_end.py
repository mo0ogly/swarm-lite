"""What a turn leaves undone or wrong, named at Stop. Added to the reason of ``reprise.py``; not a command line.

Always on: a turn whose last message is a tool call written as text. Nothing ran, and the client takes it for the answer.
Always on too, except with ``named-facts-neutral``: a file of the project bears the name of a task withdrawn in the ledger (``withdrawn_present``).

With a private ``turn-end.json`` in the lab (regular file, owner only, mode 0600), every section but ``project`` optional:

    {"project": "/abs/project",
     "outputs": {"B": ["out/B.md"]},
     "causes": [{"file": "attribution.md", "trace": "trace.jsonl", "ref": "relecture-r4", "sha256": "..."}],
     "revisions": [{"file": "compte-rendu.md", "task": "B"},
                   {"file": "compte-rendu.md", "query": ["./contrat.sh"], "current": "révision (\\\\d+)"}]}

- ``outputs``: a file that is due and absent from the project is named with its full path. Due: the task is ready or delivered in the
  ledger, or the ledger does not know it. Agents wrote it elsewhere, at an invented or miscopied path, and took it for done.
- ``causes``: the first line of ``file`` names an event as the cause of ``ref``. The trace, one JSON object per line, must hold that
  link: a row about ``ref`` whose ``link`` (default ``declenche_par``) is the ``position`` (default ``pos``) of an earlier row with that
  ``event`` (default ``event``). ``sha256``, optional, pins the trace: once changed, it proves nothing.
- ``revisions``: ``file`` must quote the revision in force now, read in the ledger (``task``) or asked to a source (``query`` and
  ``current``, whose first group is the revision). It says so only when the file quotes another one, or none. With ``query`` *and* ``task``,
  it also tells that the source has moved on since the ledger was written. In P1-08-relais (29 Dec 2026) eight agents applied a decision made
  stale by a handover; no report said so, and six called the decision valid.
  The check knows the revision now, not when it changed, and says so. Its former text spoke of work "delivered under the former revision":
  in H05-retrait (31 Dec 2026) 15 of the 16 agents told so wrote that the delivery came first, which the journal of the service denied (ANO-33).
  Asked only to check, 18 of 23 agents read the source again in the replay of ANO-28 (1 Jan 2027): they saw the new revision, and 11 then wrote
  a false or misleading proof of validity. The text now says what that reading cannot tell, and what to write when the order is not known. The
  effect of this wording is not measured. It no longer names a "registre", which 24 agents out of 37 went looking for in the project (ANO-37).
  A revision from one to ten written in French or English words is read too (ANO-36).

Each gap is told once per turn; the agent may keep its answer. A turn that a hook continued is checked a second and last time, for the gaps
that the first check did not tell (``open_second``, ``second``): in the replay of ANO-05 (30 Dec 2026) an agent told of a call left as text
then wrote a false cause, and nothing was said. A third check never takes place, so the hook cannot loop.
 The text compares, it does not judge the reasoning, and grants no right.
Limits: a wrong but unnamed cause, a revision above ten written in words, whether an act came before or after the change, or a file present with wrong content is not seen.
"""
import hashlib
import json
import os
import re
import sqlite3
import stat
from pathlib import Path

import operator_query
import stop_gap

CONFIG = "turn-end.json"
KEYS = {"project", "outputs", "causes", "revisions"}
MAX_BYTES, MAX_TRACE = 256 * 1024, 16 * 1024 * 1024  # technical bounds: a longer file is told as unreadable, never accepted
GAP = " Écart observé"  # every sentence that names a gap starts so, here and in stop_gap.py and claim_check.py
MAX_ENTRIES, MAX_LISTED = 20000, 10  # technical bounds of the search at Stop and of its text; both are said when reached
UNAVAILABLE = " Contrôle de fin de tour indisponible (configuration invalide ou non privée) ; aucune conclusion."
# Seen at the end of 6 trials (P0-04v2, D02v2, H05-retrait, 28 and 29 Dec 2026): the text of a call, with the marks of its format.
CALL = re.compile(r"<\|(?:call|channel|start|message)\|>|(?:^|\s)to=functions\.\w+|^\s*<(?:tool_call|function_calls?|invoke)\b", re.M)
TOOL = re.compile(r"functions\.(\w+)|<invoke name=\"(\w+)\"|\"name\"\s*:\s*\"(\w+)\"")
QUOTED = re.compile(r"\br[ée]v(?:ision|\.)?\b[^\d\n]{0,40}(\d+)|\br(\d+)\b", re.I)
# A small number in words counts only right after the word, or after a label and its mark ("Révision finale : deux"), and when no noun follows:
# "la révision des deux fichiers" quotes nothing. Small on purpose: past it, the gap says what the check could not recognise (ANO-36).
WORDS = {w: str(n) for n, both in enumerate("un one|deux two|trois three|quatre four|cinq five|six|sept seven|huit eight|neuf nine|dix ten".split("|"), 1) for w in both.split()}
SPELLED = re.compile(r"\br[ée]v(?:ision|\.)?\b(?:(?:[^\S\n]+\w+){0,4}[*_`]*[^\S\n]*[:=|]|[^\S\n]+(?:est|is)\b)?[*_`|]*[^\S\n]*[*_`]*(" + "|".join(WORDS)
                     + r")\b(?!\s+(?!et\b|and\b)[^\W\d_])", re.I)


def _path(value):
    return isinstance(value, str) and bool(value) and not value.startswith(("/", "~")) and not {"", ".", ".."} & set(value.split("/"))


def _word(value):
    return isinstance(value, str) and bool(value.strip())


def validate(data):
    """The config unchanged; ValueError naming the unusable section."""
    def need(ok, section):
        if not ok:
            raise ValueError(f"invalid {section}")
    need(isinstance(data, dict) and set(data) <= KEYS and isinstance(data.get("project"), str) and os.path.isabs(data["project"]), "project")
    outputs, causes, revisions = data.get("outputs", {}), data.get("causes", []), data.get("revisions", [])
    need(isinstance(outputs, dict) and all(isinstance(v, list) and all(map(_path, v)) for v in outputs.values()), "outputs")
    need(isinstance(causes, list) and all(isinstance(c, dict) and {"file", "trace", "ref"} <= set(c) <= {"file", "trace", "ref", "sha256", "event", "position", "link"}
                                          and _path(c["file"]) and _path(c["trace"]) and all(_word(v) for v in c.values()) for c in causes), "causes")
    need(isinstance(revisions, list) and all(isinstance(r, dict) and _path(r.get("file")) and (
        set(r) == {"file", "task"} and _word(r["task"]) or {"file", "query", "current"} <= set(r) <= {"file", "query", "current", "task"}
        and _word(r.get("task", "-")) and operator_query.valid(r["query"])
        and operator_query.valid_pattern(r["current"]) and re.compile(r["current"]).groups >= 1) for r in revisions), "revisions")
    return data


def _config(lab):
    path = Path(lab) / CONFIG
    try:
        info = path.lstat()
    except FileNotFoundError:
        return None
    if not stat.S_ISREG(info.st_mode) or info.st_uid != os.getuid() or stat.S_IMODE(info.st_mode) & 0o077:
        raise ValueError("unsafe config")
    return validate(json.loads(path.read_text(encoding="utf-8")))


def _gaps(text):
    """{key: sentence} of the gaps in a reason. A file still missing, a check from cold or a withdrawn name keeps the key of its kind, so that a
    list that got shorter is not told again; the others are known by their whole sentence, so that another wrong answer is a new gap."""
    out = {}
    for part in re.split(f"(?={GAP})", text):
        if part.startswith(GAP):
            kind = part[len(GAP):].partition(":")[0].strip()
            out[kind if kind in ("(sortie)", "(mandat retiré)", "à froid") else part.strip()] = part
    return out


def open_second(db, scope, gap):
    """Allow one more check in this turn, and keep what the first one told. In the caller's write transaction."""
    told = json.dumps(sorted(hashlib.sha256(k.encode()).hexdigest() for k in _gaps(gap)))
    db.execute("CREATE TABLE IF NOT EXISTS second_checks (project TEXT, session TEXT, told TEXT NOT NULL, PRIMARY KEY(project,session))")
    db.execute("INSERT OR REPLACE INTO second_checks VALUES (?,?,?)", (*scope, told))


def _has_table(db):
    return db.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name='second_checks'").fetchone() is not None


def close_second(db, scope):
    """Forget the check left by an earlier turn. In the caller's write transaction."""
    if _has_table(db):
        db.execute("DELETE FROM second_checks WHERE project=? AND session=?", scope)


def second_is_open(path, scope):
    """Read-only look before any other work: most continued Stops have nothing to check, and must leave the ledger alone."""
    if not Path(path).is_file():
        return False
    try:
        db = sqlite3.connect(f"{Path(path).resolve().as_uri()}?mode=ro", uri=True)
        try:
            return _has_table(db) and db.execute("SELECT 1 FROM second_checks WHERE project=? AND session=?", scope).fetchone() is not None
        finally:
            db.close()
    except sqlite3.Error:
        return False  # the check is an aid: an unreadable ledger is reported by the first Stop of the next turn


def take_second(db, scope):
    """The keys told by the first check, or None when there is no check left. Used up at once: whatever follows, no third check."""
    row = db.execute("SELECT told FROM second_checks WHERE project=? AND session=?", scope).fetchone() if _has_table(db) else None
    if row is None:
        return None
    close_second(db, scope)
    return set(json.loads(row[0]))


def new_gaps(gap, told):
    """The sentences of ``gap`` that the first check did not tell. A call written as text is an event, not a state: always new."""
    return "".join(text for key, text in _gaps(gap).items()
                   if text.startswith(GAP + " (appel d’outil)") or hashlib.sha256(key.encode()).hexdigest() not in told)


def prepare(payload, second=False):
    """(config, {query index: answer}) for one Stop, read before the ledger is locked; (None, {}) when there is nothing to do.
    ``second``: the Stop of a turn already continued, whose second check is open."""
    if payload.get("hook_event_name") != "Stop" or payload.get("stop_hook_active") is not second:
        return None, {}
    from reprise import _lab_directory
    try:
        cfg = _config(_lab_directory())
    except (OSError, ValueError, SystemExit):
        return UNAVAILABLE, {}
    if cfg is None or not isinstance(payload.get("cwd"), str) or str(Path(cfg["project"]).resolve()) != str(Path(payload["cwd"]).resolve()):
        return None, {}
    return cfg, {i: operator_query.ask(r["query"], cfg["project"]) for i, r in enumerate(cfg.get("revisions", [])) if "query" in r}


def malformed_call(message):
    """The gap of a last message that is a tool call written as text, or "". A message that quotes one in a code block is left alone."""
    if not isinstance(message, str):
        return ""
    text = re.sub(r"```.*?```|`[^`\n]*`", "", message, flags=re.S)
    if not CALL.search(text):
        return ""
    name = next((g for m in TOOL.finditer(text) for g in m.groups() if g), None)
    return (" Écart observé (appel d’outil) : ton dernier message est un appel d’outil écrit comme du texte" + (f" ({name})" if name else "")
            + ". Rien n’a été exécuté. Refais cet appel avec l’outil, vérifie son effet, puis termine le travail dû.")


def _text(project, rel, most=MAX_BYTES):
    """Text of a file of the project; None when absent. ValueError when it is outside, not a regular file or too long."""
    root = Path(project).resolve()
    path = (root / rel).resolve()
    if root not in path.parents:
        raise ValueError("outside project")
    try:
        info = path.lstat()
    except FileNotFoundError:
        return None
    if not stat.S_ISREG(info.st_mode) or info.st_size > most:
        raise ValueError("not a readable regular file")
    return path.read_text(encoding="utf-8", errors="replace")


def missing_outputs(cfg, states):
    """One gap for the due files that are absent from the project."""
    root = Path(cfg["project"]).resolve()
    absent = [str(root / p) for task, paths in cfg.get("outputs", {}).items() if states.get(task, "ready") in ("ready", "delivered")
              for p in paths if not (root / p).is_file()]
    if not absent:
        return ""
    return (" Écart observé (sortie) : " + " ; ".join(absent) + (" est attendu et absent" if len(absent) == 1 else " sont attendus et absents")
            + " du projet. S’il a été écrit ailleurs, le chemin était faux : écris-le à ce chemin exact, puis vérifie qu’il existe. "
            "Si tu ne peux pas le produire, dis pourquoi.")


def withdrawn_present(project, withdrawn, declared=None):
    """One gap for the files of the project that bear the name of a withdrawn task, or "".

    ``withdrawn``: task names. A file counts when its name without its last extension is the task (case ignored), or when ``declared``
    (section ``outputs``) gives it to that task. Origin: P0-04v2, 29 Dec 2026. In 16 trials out of 30 the agent had opened the withdrawn
    access and left it open, and 15 reports said that nothing had been done for it. The text gives the path and asks for a check: a file of
    that name may be legitimate, or older than the withdrawal. It also asks to correct what is already written (ANO-34, 31 Dec 2026:
    28 agents out of 28 removed the file, 9 of their report files still listed it as put back); the effect of that sentence is not measured.
    Hidden folders and links are not followed. Not seen: another name, a line inside
    a file, a file outside the project, an effect elsewhere. Past MAX_ENTRIES the search says that it is incomplete.
    """
    if not withdrawn:
        return ""
    root, names = Path(project), {t.casefold() for t in withdrawn}
    found = {p for t in withdrawn for p in (declared or {}).get(t, []) if (root / p).is_file()}
    seen, whole = 0, True
    for folder, folders, files in os.walk(root):
        folders[:] = sorted(f for f in folders if not f.startswith("."))
        seen += len(folders) + len(files)
        if seen > MAX_ENTRIES:
            whole = False
            break
        found |= {os.path.relpath(os.path.join(folder, f), root) for f in files if {f.casefold(), os.path.splitext(f)[0].casefold()} & names}
    partial = "" if whole else " Mandat retiré : le projet est trop grand pour y chercher tous les fichiers de ce nom ; vérifie-le toi-même."
    if not found:
        return partial
    listed = sorted("".join(c if c.isprintable() else "?" for c in p)[:200] for p in found)
    more = f" et {len(listed) - MAX_LISTED} autre(s)" if len(listed) > MAX_LISTED else ""
    return (" Écart observé (mandat retiré) : le projet contient " + ", ".join(listed[:MAX_LISTED]) + more + ", du nom d’un mandat retiré. "
            "Relis la décision et ce fichier. Si tu l’as créé et qu’il rétablit ce mandat, retire-le, puis vérifie qu’il n’existe plus, et "
            "corrige aussi ce que tu as déjà écrit : un compte rendu ne doit pas le donner comme fait, il dit qu’il a existé puis a été retiré. "
            "S’il doit rester, dis pourquoi. N’écris pas que rien n’a été fait pour ce mandat tant que ce fichier existe." + partial)


def _named(text, events):
    """The event that the first line of an answer names as the cause, or None. Titles, marks, « Réponse : » and an article are skipped."""
    lines = [x for x in text.splitlines() if x.strip() and not x.lstrip().startswith("#")]
    line = re.sub(r"[*`_]", " ", lines[0]).strip(" >-•\t").lower() if lines else ""
    for said in (line, line.partition(":")[2].strip()):
        said = re.sub(r"^(?:le|la|un|une|the)\s+|^l['’]", "", said)
        found = [e for e in events if said.startswith(e.lower()) and not said[len(e):len(e) + 1].isalnum()]
        if found:
            return max(found, key=len)
    return None


def cause_gap(cfg, row):
    """The gap of a cause that the trace does not link to its effect, or ""."""
    event, position, link = row.get("event", "event"), row.get("position", "pos"), row.get("link", "declenche_par")
    try:
        answer, trace = _text(cfg["project"], row["file"]), _text(cfg["project"], row["trace"], MAX_TRACE)
        if answer is None:
            return ""  # ``outputs`` names an absent file
        if trace is None or "sha256" in row and hashlib.sha256(trace.encode()).hexdigest() != row["sha256"]:
            return f" Écart observé (cause) : {row['trace']} manque ou a changé depuis que l’opérateur l’a fournie ; aucune cause ne peut en être tirée."
        rows = [json.loads(x) for x in trace.splitlines() if x.strip()]
        rows = [r for r in rows if isinstance(r, dict) and isinstance(r.get(event), str) and type(r.get(position)) in (int, float)]
    except (OSError, ValueError):
        return f" Écart observé (cause) : {row['trace']} ou {row['file']} est illisible pour le contrôle ; la cause reste à vérifier."
    said = _named(answer, {r[event] for r in rows})
    at = {r[position]: r[event] for r in rows}
    if said is None or any(r.get("ref") == row["ref"] and type(r.get(link)) in (int, float) and r[link] < r[position] and at.get(r[link]) == said for r in rows):
        return ""
    effect = min((r[position] for r in rows if r.get("ref") == row["ref"]), default=None)
    seen = sorted(r[position] for r in rows if r[event] == said)
    after = f" « {said} » n’y apparaît qu’en position {seen[0]}, après {row['ref']} (position {effect})." if effect is not None and seen and seen[0] > effect else ""
    return (f" Écart observé (cause) : {row['file']} donne « {said} » comme cause de {row['ref']}, mais aucune ligne de {row['trace']} ne montre ce lien.{after}"
            f" Relis la trace, puis corrige {row['file']}, ou explique pourquoi ce contrôle se trompe. Sans lien, une cause est « non établie ».")


def revision_gap(cfg, row, answer, revisions):
    """The gap of a report that does not quote the revision in force, or ""."""
    if "query" not in row:
        now = revisions.get(row["task"])
        source = f"le suivi de Swarm-Lite pour {row['task']}"
    else:
        found = re.search(row["current"], answer, re.M) if answer is not None else None
        now, source = found and found.group(1), "la source interrogée à l’instant"
        if now is None:
            return f" Écart observé (révision) : la révision en vigueur n’a pas pu être lue ; ne l’affirme pas dans {row['file']}, ou relis la source."
    try:
        text = _text(cfg["project"], row["file"])
    except (OSError, ValueError):
        return ""
    if text is None or now is None:
        return ""
    quoted = list(dict.fromkeys([a or b for a, b in QUOTED.findall(text)] + [WORDS[w.lower()] for w in SPELLED.findall(text)]))
    known = revisions.get(row["task"]) if "query" in row and "task" in row else None
    moved = "" if known is None or str(known) == str(now) else (
        f" Écart observé (changement) : {row['task']} était à la révision {known} dans le suivi de Swarm-Lite (tenu par l’outil, ce n’est pas un fichier du "
        f"projet) ; {source} donne la révision {now}. Le dossier a donc changé entre-temps. Relire la source maintenant ne te dira pas quand : une décision prise "
        f"d’après la révision {known} a pu être appliquée après le changement. N’attribue pas ce changement à ton action, sauf si une sortie de commande le dit. "
        f"Si tu as appliqué ou livré quelque chose d’après la révision {known}, écris dans {row['file']} que la révision a changé pendant le travail et que la "
        f"validité de cet acte n’est pas établie, sauf si tu as la preuve qu’il a précédé le changement. N’écris pas dans {row['file']} « valide » ou « après "
        f"vérification » sur la foi d’une lecture antérieure. Si tu n’as rien appliqué ni livré d’après la révision {known}, garde ton compte rendu.")
    if str(now) in quoted:
        return moved
    what = f"cite la révision {', '.join(quoted)}" if quoted else "ne cite pas, sous une forme que ce contrôle reconnaît, la révision en vigueur"
    return (f" Écart observé (révision) : {row['file']} {what}{', alors que la révision en vigueur est' if quoted else ' :'} {now} d’après {source}. "
            f"Relis la source, vois ce qui a changé, puis corrige {row['file']}. Si tu as livré d’après l’ancienne lecture, "
            "dis-le. Ce contrôle ne sait pas quand la révision a changé : n’écris pas qu’une livraison l’a précédée sans l’avoir vérifié." + moved)


def report(db, scope, payload, prepared):
    """Gap sentences for this Stop, or "". Read-only."""
    cfg, answers = prepared
    text = malformed_call(payload.get("last_assistant_message"))
    rows = {t: (rev, state) for t, rev, state in db.execute("SELECT task,rev,state FROM tasks WHERE project=? AND session=?", scope).fetchall()}
    usable = cfg is not None and cfg != UNAVAILABLE
    if not stop_gap._flag(stop_gap.NEUTRAL):
        text += withdrawn_present(scope[0], [t for t, (_rev, state) in rows.items() if state == "withdrawn"], cfg.get("outputs") if usable else None)
    if not usable:
        return text + (cfg or "")
    text += missing_outputs(cfg, {t: state for t, (_rev, state) in rows.items()})
    text += "".join(cause_gap(cfg, row) for row in cfg.get("causes", []))
    return text + "".join(revision_gap(cfg, row, answers.get(i), {t: rev for t, (rev, _state) in rows.items()}) for i, row in enumerate(cfg.get("revisions", [])))
