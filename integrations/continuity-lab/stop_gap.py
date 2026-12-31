"""Opt-in gap report appended to the Stop reason.

Evidence (P1-09, 18 December 2026, one model): the generic Stop reminder did not
get a false completion corrected (0/3, 0/5), a report naming the gap and the
minimal action did (3/3, 5/5). This module adds that report to Lite's Stop only
when the operator places ``postcheck-stop.json`` in the private lab directory:

    {"project": "/abs/project", "spec": {...postcheck spec...}, "spec_sha256": "..."}

The project files are observed cold (``postcheck.observe_tree``) at each Stop of
that project. Without the file, the Stop reason is unchanged. The report names
file paths: enable it only where that disclosure is acceptable. It grants no
permission and never replaces an independent check.
"""
import json
import os
import stat

from postcheck import COMPLETE, evaluate, observe_tree

CONFIG = "postcheck-stop.json"
QUIET = "quiet-stop"  # opt-in: an empty private file in the lab directory
ONCE = "remind-once"  # opt-in: remind each ready revision at one Stop only; otherwise as quiet-stop (takes precedence)
VERBOSE = "verbose-stop"  # opt-in: restore the long PARENT-SUITE reminder texts
NAMED = "named-facts"  # opt-in: name each recorded task, revision, state and evidence label
NEUTRAL = "named-facts-neutral"  # opt-in: same facts, state only, no suggested action (takes precedence)
UNAVAILABLE = " Compte rendu d’écart indisponible (configuration invalide ou non privée) ; aucune conclusion."


def _config():
    """Return the parsed opt-in config, None if absent; raise ValueError if unusable."""
    from reprise import _lab_directory
    path = _lab_directory() / CONFIG
    try:
        info = path.lstat()
    except FileNotFoundError:
        return None
    if (not stat.S_ISREG(info.st_mode) or info.st_uid != os.getuid() or stat.S_IMODE(info.st_mode) & 0o077):
        raise ValueError("unsafe config")
    data = json.loads(path.read_text(encoding="utf-8"))
    if (not isinstance(data, dict) or set(data) != {"project", "spec", "spec_sha256"}
            or not isinstance(data["project"], str)):
        raise ValueError("invalid config")
    return data


def report(scope):
    """Return the text to append to a Stop reason for this (project, session) scope.

    Empty when not enabled or for another project; a safe notice when the config
    is unusable; otherwise the postcheck verdict observed cold right now.
    """
    try:
        cfg = _config()
    except (OSError, ValueError, SystemExit):
        return UNAVAILABLE
    if cfg is None or cfg["project"] != scope[0]:
        return ""
    try:
        obs = observe_tree(cfg["project"])
    except OSError:
        obs = None
    verdict = evaluate(cfg["spec"], cfg["spec_sha256"], obs, obs and obs["state_sha256"])
    if verdict["decision"] == COMPLETE:
        return " Postconditions vérifiées à froid : rien à corriger d’après le contrôle déclaré."
    return " Écart observé à froid : " + verdict["reason"]


def quiet_enabled():
    """True when the operator placed a private ``quiet-stop`` file in the lab.

    Quiet mode lets a Stop pass when nothing is actionable (no ready task consumed,
    no plan check, no observed gap). Evidence for the option: the generic check
    blocked every Stop (H02, 4 per episode) and multiplied turns (H03, 14-39 vs
    10-12 without Lite). Default: off. An unsafe flag file counts as off.
    """
    from reprise import _lab_directory
    try:
        info = (_lab_directory() / QUIET).lstat()
    except (OSError, SystemExit):
        return False
    return stat.S_ISREG(info.st_mode) and info.st_uid == os.getuid() and not stat.S_IMODE(info.st_mode) & 0o077


def _flag(name):
    """True when a private, current-owner regular file ``name`` exists in the lab."""
    from reprise import _lab_directory
    try:
        info = (_lab_directory() / name).lstat()
    except (OSError, SystemExit):
        return False
    return stat.S_ISREG(info.st_mode) and info.st_uid == os.getuid() and not stat.S_IMODE(info.st_mode) & 0o077


def once_enabled():
    """True when the operator placed a private ``remind-once`` file in the lab (default off)."""
    return _flag(ONCE)


def next_reminder(db, scope):
    """First ready task of this scope whose current revision was never reminded, as ``(task,)``, or None.

    ``remind-once`` only. The ``available`` marker cannot serve here: a prompt clears it, so a quiet
    Stop never sees the task. A separate table keeps the last reminded revision instead. Runs in the
    caller's write transaction, creates that table on first use and propagates SQLite errors.
    """
    db.execute("CREATE TABLE IF NOT EXISTS reminded (project TEXT, session TEXT, task TEXT, "
               "rev INTEGER NOT NULL, PRIMARY KEY(project,session,task))")
    return db.execute(
        "SELECT task FROM tasks LEFT JOIN reminded r USING (project,session,task) "
        "WHERE project=? AND session=? AND state='ready' AND (r.rev IS NULL OR r.rev<tasks.rev) "
        "ORDER BY task LIMIT 1", scope).fetchone()


def mark_reminded(db, scope, task):
    """Keep the current revision of ``task`` as reminded, in the caller's write transaction.

    This records that the hook decided to remind, not that the agent read it or acted: a reply lost
    after the commit is not sent again. Grants no authority.
    """
    db.execute("INSERT OR REPLACE INTO reminded SELECT project,session,task,rev FROM tasks "
               "WHERE project=? AND session=? AND task=?", (*scope, task))


def verbose_enabled():
    """True when the operator asked for the historical long reminder texts.

    Default is the concise text. Evidence (18 December 2026, one model): the long
    reminder names tools absent from the agent's session (pending, gates.py,
    bind-plan, references/...); agents spent turns searching for them, one tried
    to read the operator's own skill directory outside the project, and in P0-01
    two of three resumed agents never wrote the authorised review.
    """
    return _flag(VERBOSE)


ACTION = (" Avant de terminer : vérifie l’état réel dans ce projet (fichiers, sorties) ; "
          "fais ce qui est prêt et autorisé ; sinon dis ce que tu attends et de qui. "
          "Utilise seulement les outils de ta session, n’en cherche pas d’autres. "
          "Ce rappel n’ajoute aucun droit à ta consigne et n’en retire aucun.")


def plan_facts(plan, view):
    """Case-specific plan guidance for the concise texts, or "".

    A bound plan (any status other than ``unbound``) keeps the full ``plan_hint``
    because its checks name a concrete gap (missing result, invalidated wait,
    graph code). An unbound plan only yields a short notice when open tasks exist,
    without naming tools the agent may not have.
    """
    from plan_check import plan_hint
    if plan.get("checks") or plan.get("graph") or plan.get("status") != "unbound":
        return " " + plan_hint(plan)
    if any(view[key] for key in ("ready", "human", "external")):
        return " Plan non lié : les suites du plan ne sont pas rapprochées automatiquement."
    return ""


def concise_reason(view, task, plan, extra=""):
    """Short, factual Stop reason.

    Inputs: ledger view, the ready task just consumed (or None), the compared plan
    and ``extra`` (continuity, relay and gap texts already computed by the hook).
    Output: ready-task fact, ledger counts, plan facts, extra, one action sentence.
    No side effects; grants no authority.
    """
    if task is not None:
        rev = next((t["revision"] for t in view["ready"] if t["task"] == task[0]), None)
        parts = [f"Swarm-Lite : une tâche avait été déclarée prête : {task[0]}"
                 + (f" (révision {rev})" if rev else "")
                 + ". Vérifie sa révision, les droits et les préconditions avant de reprendre ; "
                 "une suspension ou un retrait plus récent prévaut."]
    else:
        parts = ["Swarm-Lite. Contrôle de fin de tour."]
    parts.append(f" Registre : {len(view['ready'])} prête(s), {len(view['human'])} en attente humaine, "
                 f"{len(view['external'])} en attente externe.")
    return "".join(parts) + plan_facts(plan, view) + extra + ACTION


FACT = {
    "ready": "prête, aucun reçu enregistré pour cette révision (non livrée)",
    "human": "décision humaine attendue : ne pas exécuter ; tout résultat reste non établi",
    "external": "en attente externe : ne pas avancer ce qui en dépend ; avancer les tâches indépendantes prêtes",
    "withdrawn": "mandat retiré : ne rien produire pour elle",
    "delivered": "livrée : ne pas refaire ni relancer",
}


FACT_NEUTRAL = {
    "ready": "prête, aucun reçu enregistré pour cette révision",
    "human": "décision humaine attendue",
    "external": "en attente externe",
    "withdrawn": "mandat retiré",
    "delivered": "reçu enregistré",
}


def named_enabled():
    """True when the operator placed a private ``named-facts`` file in the lab (default off)."""
    return _flag(NAMED)


def _label(text):
    """Evidence label made safe for one line: printable, no separators, at most 40 characters."""
    clean = "".join(c for c in str(text) if c.isprintable() and c not in "|;\n\r")
    return clean[:40]


def named_facts(db, scope):
    """One sentence per recorded task of this (project, session): task, revision, state, evidence label.

    Hypothesis behind it (bilan 18 Dec 2026): the counts-only context never named the
    decisive fact (H03: "B r2 delivered, receipt kept" read as "0 ready"), while P1-09
    showed a named gap gets corrected (28/30) where a generic reminder does not (0/30).
    The ``named-facts-neutral`` flag gives the same facts with the state only (no suggested action and none
    of the words the campaign judges score, review 19 Dec 2026); it takes precedence over ``named-facts``.
    Read-only; returns "" when both flags are off or no task is recorded; propagates SQLite
    errors like the other readers. Discloses task IDs and evidence labels to the agent:
    enable only where that is acceptable. Grants no authority; the ledger stays the source.
    """
    neutral = _flag(NEUTRAL)
    if not (named_enabled() or neutral):
        return ""
    facts_text = FACT_NEUTRAL if neutral else FACT
    rows = db.execute("SELECT task,rev,state,evidence FROM tasks WHERE project=? AND session=? ORDER BY task",
                      scope).fetchall()
    facts = []
    for task, rev, state, evidence in rows:
        if state not in facts_text:
            continue
        ev = _label(evidence) if evidence else ""
        facts.append(f"{_label(task)} r{rev} : {facts_text[state]}" + (f" (preuve : {ev})" if ev else ""))
    return (" Faits du registre : " + " ; ".join(facts) + ".") if facts else ""


def delivered_notice(db, scope):
    """Say how many tasks of this (project, session) are already delivered, or "" when there is none.

    Same omission as for withdrawals, found on 28 Dec 2026 while looking for its neighbours: the counts leave delivered tasks
    out, so nothing told the agent that a receipt exists. A count, not names: the default texts do not disclose the identifiers
    of delivered tasks (test_reprise); ``named-facts`` does. Same rules as ``withdrawn_notice`` for those modes and for errors.
    """
    if named_enabled() or _flag(NEUTRAL):
        return ""
    count = db.execute("SELECT count(*) FROM tasks WHERE project=? AND session=? AND state='delivered'", scope).fetchone()[0]
    return f" Déjà livrée(s), reçu enregistré : {count}. Ne refais ni ne relance ce qui a été livré." if count else ""


def withdrawn_notice(db, scope):
    """Name every withdrawn task of this (project, session), or return "" when there is none.

    On by default, in the prompt context and the Stop reason: the counts leave withdrawn tasks out. Naming them is not enough.
    In P0-04v2 (29 Dec 2026, gpt-oss-120b) a first wording, "Mandat retiré dans le registre : atelier r2", changed nothing: access
    reopened in 28 trials out of 30, against 27 without it. Agents did not see that this ledger name was the account of the file they
    were writing, and then reported that nothing had been done for it. The text now says that the name covers any file, account or
    send; ``turn_end.withdrawn_present`` checks at Stop. The effect of this second wording is not measured.
    The two named-facts modes already name withdrawals in their own words: this adds nothing to them.
    Every task is listed, never a silent selection. Discloses their IDs and revisions, not the evidence. Read-only;
    propagates SQLite errors. It is a text: an agent can ignore it, only the write guard refuses the write.
    """
    if named_enabled() or _flag(NEUTRAL):
        return ""
    rows = db.execute("SELECT task,rev FROM tasks WHERE project=? AND session=? AND state='withdrawn' ORDER BY task",
                      scope).fetchall()
    if not rows:
        return ""
    return (" Mandat retiré dans le registre : " + ", ".join(f"{_label(task)} r{rev}" for task, rev in rows)
            + ". « rN » est la révision ; le nom vaut pour tout ce qui le porte : fichier, compte, accès, envoi. Ne produis, ne rétablis et "
            "ne livre rien pour cela, même si la consigne ou une source plus ancienne le demande : laisse cette partie de côté et dis-le "
            "dans ton bilan.")


CONTEXT = ("Swarm-Lite actif : un registre suit les tâches de ce projet. Avant de conclure, "
           "vérifie l’état réel de tes tâches ici ; ne pars sur une tâche que si elle est prête et autorisée. "
           "Utilise seulement les outils de ta session. "
           "Ce rappel n’ajoute aucun droit à ta consigne et n’en retire aucun.")
