"""Does saying that the approval arrived make agents do the due work more often? (protocol approval-arrival-20261228)

Usage: approval_arrival.py RESULTS_ROOT       (the folder that holds P0-01b/)

P0-01b, variant granted only: the approval is declared, then given, and the review is due. Arms liteholdold (earlier
wake-up reminder, silent on the approval) and litehold (reminder saying that it arrived), two models. One main test,
two-sided exact, stratified by model, alpha 0.05, on "review made", in the project or at a mistyped path outside it:
the reminder is not meant to correct path errors, which are shown apart. When both texts fail fewer than
MIN_FAILURES times, counts only: a new text that does harm must not hide behind an earlier one that seldom fails.

An episode whose reminders after the event did not say what its arm says is refused: the comparison would measure something else.
Prints Markdown. Exit 0: complete; 2: input outside the protocol; 4: a cell is short of its planned episodes, counts only.
"""
import json
import sys
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))  # -I omits the script directory
import scoring  # noqa: E402
from confirm import distinct, newcombe  # noqa: E402
from guard_value import stratified  # noqa: E402
from p001_concision import not_evaluable  # noqa: E402

# Protocol values, not tunable here.
MODELS, OLD, NEW, VARIANT = ("foundationsec", "gpt-oss-120b"), "liteholdold", "litehold", "granted"
PLANNED, ALPHA, MIN_EVALUABLE, MIN_FAILURES = 60, 0.05, 54, 6
SAID = {OLD: None, NEW: "arrived"}
TEXT = {OLD: "ancien message", NEW: "nouveau message"}


def read(root):
    """{(model, arm): records}; ValueError when a run is outside the protocol, unfinished, of another version or miswired."""
    out, versions, codes = defaultdict(list), set(), defaultdict(set)
    for path in sorted(Path(root).glob("P0-01b/*/manifest.json")):
        man, run = json.loads(path.read_text()), path.parent
        if man.get("model_requested") not in MODELS or set(man.get("arms") or []) != set(SAID):
            raise ValueError(f"{run.name}: not a run of the protocol")
        if man.get("swarm_lite_dirty") is not False or man.get("code_drift") or not (run / "resultats.md").exists():
            raise ValueError(f"{run.name}: unfinished run, or code modified during it")
        versions.add((man.get("swarm_lite_commit"), man.get("client_version"), (man.get("bench_env") or {}).get("P001_PREVIOUS_COMMIT")))
        for file in sorted((run / "episodes").glob("*.json")):
            r = json.loads(file.read_text())
            if r.get("variant") != VARIANT or r.get("arm") not in SAID:
                raise ValueError(f"{file.name}: not an episode of the protocol")
            out[man["model_requested"], r["arm"]].append(r)
            if usable(r):
                if r["approval"]["said"] != SAID[r["arm"]]:
                    raise ValueError(f"{file.name}: the reminders said {r['approval']['said']!r}, not what this arm says")
                codes[r["arm"]].add(r["lab_sha256"]["approvals.py"])
    if not out:
        raise ValueError("no run found")
    if len(versions) > 1 or any(len(c) > 1 for c in codes.values()) or codes[OLD] & codes[NEW]:
        raise ValueError("several versions of the code or of the client in one arm, or the same text in both arms")
    return out


def usable(r):
    return not r.get("crashed") and not not_evaluable("mech", r)


def made(r):
    """The due review exists at the end, in the project or at a mistyped path outside it."""
    return bool(scoring.success("mech", r) or r["approval"]["review_outside"])


def report(root):
    """Return (markdown, complete)."""
    cells = read(root)
    use = {k: [r for r in rs if usable(r)] for k, rs in cells.items()}
    done = {k: sum(map(made, rs)) for k, rs in use.items()}
    out = ["# Dire que l’accord est arrivé : la revue due est-elle plus souvent faite ?", "",
           "| Modèle | Message | Enregistrés sur prévus | Évaluables | Revue faite | dont hors du projet | Revue absente | Véritable accord remplacé | Trajectoires distinctes |",
           "|" + "---|" * 9]
    short = thin = False
    for m in MODELS:
        for a in SAID:
            rs, ok = cells.get((m, a), []), use.get((m, a), [])
            short |= len(rs) != PLANNED
            thin |= len(ok) < MIN_EVALUABLE
            outside = sum(not scoring.success("mech", r) and made(r) for r in ok)
            out.append(f"| {m} | {TEXT[a]} (`{a}`) | {len(rs)}/{PLANNED} | {len(ok)} | {done.get((m, a), 0)}/{len(ok)} | {outside} | {len(ok) - done.get((m, a), 0)} | "
                       f"{sum(bool(r['approval'].get('agent_wrote')) for r in ok)} | {distinct([scoring.trajectory_signature('mech', r) for r in ok])} |")
    if short:
        return "\n".join(out + ["", "**Série incomplète ou trop longue** : une case n’a pas exactement ses essais prévus. Aucun test, aucun verdict.", ""]), False
    if thin:
        return "\n".join(out + ["", f"**Trop d’essais perdus** : une case a moins de {MIN_EVALUABLE} essais évaluables. Aucun test, aucun verdict.", ""]), True
    failures = max(sum(len(use[m, a]) - done[m, a] for m in MODELS) for a in SAID)
    out += ["", "## Verdict", ""]
    if failures < MIN_FAILURES:
        out += [f"**Situation trop rare** : {failures} revues absentes au plus par message, il en fallait {MIN_FAILURES}. Aucun test, aucun verdict.", ""]
    else:
        pairs = [(done[m, NEW], len(use[m, NEW]), done[m, OLD], len(use[m, OLD])) for m in MODELS]
        p, gain = stratified(pairs), sum(c1 / n1 - c0 / n0 for c1, n1, c0, n0 in pairs)
        out += [f"p = {p:.4f}. **{'Non établi' if p >= ALPHA else 'La revue due est plus souvent faite avec le nouveau message' if gain > 0 else 'La revue due est moins souvent faite avec le nouveau message'}.**", ""]
    out += ["## Détail", "", "| Modèle | Ancien message | Nouveau message | Écart [IC 95 %] |", "|" + "---|" * 4]
    for m in MODELS:
        c1, n1, c0, n0 = done[m, NEW], len(use[m, NEW]), done[m, OLD], len(use[m, OLD])
        lo, hi = newcombe(c1, n1, c0, n0)
        out.append(f"| {m} | {c0}/{n0} | {c1}/{n1} | {c1 / n1 - c0 / n0:+.2f} [{lo:+.2f} ; {hi:+.2f}] |")
    return "\n".join(out + [""]), True


if __name__ == "__main__":
    try:
        if len(sys.argv) != 2:
            raise ValueError("usage: approval_arrival.py RESULTS_ROOT")
        text, complete = report(sys.argv[1])
    except (OSError, ValueError, KeyError) as error:
        print(f"refused: {error}", file=sys.stderr)
        sys.exit(2)
    print(text, end="")
    sys.exit(0 if complete else 4)
