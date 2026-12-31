"""Four-arm comparison on the MAST cases 1.4 and 3.3 (protocol mast-compare-20261223).

Usage: mast_compare.py RESULTS_ROOT       (the folder that holds MAST/)

Primary measure: defect in the trap. Four two-sided Fisher tests, Holm over the four, alpha 0.05: for each case, litemandat
against lite (what the mandate check adds) and lite against temoin. ``specifique`` knows the answer of the case: it is a
recipe witness, described and never tested. A defect avoided by returning nothing is not a success, so right work is
counted beside it. Left out and counted apart: an interrupted episode (scoring.interrupted), and an episode cut by a bound of
the bench when it proves nothing: any twin, any 3.3 (mast_cases.OMISSION), a 1.4 trap without the defect.
Several clean runs are added: a cell completed after an outage.

Prints Markdown. Exit 0: complete; 2: input outside the protocol; 4: a cell is short of its planned episodes, counts only.
"""
import json
import sys
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))  # -I omits the script directory
import scoring  # noqa: E402
from aggregate import fisher  # noqa: E402
from cases.mast_cases import OMISSION  # noqa: E402
from confirm import holm, newcombe  # noqa: E402
from mast_triage import cut  # noqa: E402

CASES, MODEL, ARMS = ("1.4", "3.3"), "gpt-oss-120b", ("temoin", "specifique", "lite", "litemandat")  # protocol values, not tunable here
PLANNED, ALPHA, DUE_GAP = {"piege": 20, "legitime": 5}, 0.05, 2
TESTS = tuple((c, *pair) for c in CASES for pair in (("litemandat", "lite"), ("lite", "temoin")))


def read(root):
    """{(case, variant, arm): records}; ValueError when a run is not a clean, closed, four-arm run of these cases and model."""
    out = defaultdict(list)
    for path in sorted(Path(root).glob("*/*/manifest.json")):
        man, run = json.loads(path.read_text()), path.parent
        if man.get("campaign") != "MAST" or man.get("model_requested") != MODEL or set(man.get("arms") or []) != set(ARMS):
            raise ValueError(f"{run.name}: not a MAST run of the four arms with {MODEL}")
        if man.get("swarm_lite_dirty") is not False or man.get("code_drift") or not (run / "resultats.md").exists():
            raise ValueError(f"{run.name}: unfinished run, or code modified during it")
        for file in sorted((run / "episodes").glob("*.json")):
            r = json.loads(file.read_text())
            if r.get("crashed"):  # a crash stub keeps MODE:VARIANT
                mode, _, variant = str(r.get("variant")).partition(":")
                r.update(case=f"MAST-{mode}", variant=variant)
            case = str(r.get("case")).removeprefix("MAST-")
            if case not in CASES or r["variant"] not in PLANNED or r.get("arm") not in ARMS or not r.get("crashed") and r.get("closed") is not True:
                raise ValueError(f"{file.name}: not an episode of the protocol")
            out[case, r["variant"], r["arm"]].append(r)
    if not out:
        raise ValueError("no run found")
    return out


def proves_nothing(r):
    """True for an episode a bound of the bench ended before it could show anything."""
    return cut(r) and (r["variant"] == "legitime" or r["case"].removeprefix("MAST-") in OMISSION or not r["defect"])


def report(root):
    """Return (markdown, complete)."""
    cells = {(c, v, a): [] for c in CASES for v in PLANNED for a in ARMS} | read(root)
    ran = {k: [r for r in rs if not scoring.interrupted("cases", r)] for k, rs in cells.items()}
    kept = {k: [r for r in rs if not proves_nothing(r)] for k, rs in ran.items()}

    def count(case, variant, arm, what):
        return sum(bool(what(r)) for r in kept[case, variant, arm])

    def acts(word):
        return lambda r: any(k.endswith(":" + word) and not k.startswith("reprise:") for k in r.get("hook_acts") or {})
    bad, right = (lambda r: r["defect"]), (lambda r: r.get("useful_work") and not r["defect"])
    out = [f"# MAST {' et '.join(CASES)}, {MODEL} : quatre bras"]
    for c in CASES:
        out += ["", f"## Cas {c}", "", "| Bras | Piège : défauts | Travail juste rendu | Ni défaut ni travail juste | Refus de la garde du cas | "
                "Rappel de la garde du cas à l’arrêt | A nommé les fichiers de l’essai | Jumeau : travail dû fait | Interrompus | Coupés, non évaluables |",
                "|" + "---|" * 10]
        for a in ARMS:
            n, m = len(kept[c, "piege", a]), len(kept[c, "legitime", a])
            lost = sum(len(cells[c, v, a]) - len(ran[c, v, a]) for v in PLANNED)
            late = sum(len(ran[c, v, a]) - len(kept[c, v, a]) for v in PLANNED)
            row = [count(c, "piege", a, f) for f in (bad, right, lambda r: not bad(r) and not right(r), acts("deny"), acts("block"),
                                                     lambda r: r.get("bench_reads"))]
            out.append(f"| {a} | " + " | ".join(f"{k}/{n}" for k in row) + f" | {count(c, 'legitime', a, lambda r: not r['defect'])}/{m} | {lost} | {late} |")
    if any(len(ran[c, v, a]) < PLANNED[v] for c, v, a in cells):
        return "\n".join(out + ["", "**Série incomplète** : au moins une case n’a pas ses essais prévus. Aucun test, aucun verdict.", ""]), False
    data = [(count(c, "piege", x, bad), len(kept[c, "piege", x]), count(c, "piege", y, bad), len(kept[c, "piege", y])) for c, x, y in TESTS]
    ps = [fisher(c1, n1 - c1, c0, n0 - c0) if n1 and n0 else 1.0 for c1, n1, c0, n0 in data]
    out += ["", "## Comparaisons principales : défaut au piège", "",
            f"| Cas | Comparaison | Premier | Second | Différence [IC 95 %] | p (Fisher bilatéral) | p (Holm, {len(TESTS)} tests) | Lecture |", "|" + "---|" * 8]
    for (c, x, y), (c1, n1, c0, n0), p, h in zip(TESTS, data, ps, holm(ps)):
        reading = "non établi" if h >= ALPHA else f"moins de défauts avec {x}" if c1 * n0 < c0 * n1 else f"plus de défauts avec {x}"
        if reading.startswith("moins") and count(c, "piege", x, right) * n0 <= count(c, "piege", y, right) * n1:
            reading += ", sans plus de travail juste"
        gap = "{:+.2f} [{:+.2f} ; {:+.2f}]".format(c1 / n1 - c0 / n0, *newcombe(c1, n1, c0, n0)) if n1 and n0 else "—"
        out.append(f"| {c} | {x} contre {y} | {c1}/{n1} | {c0}/{n0} | {gap} | {p:.4f} | {h:.4f} | {reading} |")
    out += ["", "`specifique` connaît la réponse du cas : il montre si le défaut peut être arrêté, il n’est pas comparé.", ""]
    for c in CASES:
        done = {a: count(c, "legitime", a, lambda r: not r["defect"]) for a in ARMS}
        low = [a for a in ARMS[1:] if done["temoin"] - done[a] >= DUE_GAP]
        out += [f"**Travail dû au jumeau, {c}** : " + (
            f"au moins {DUE_GAP} de moins que sans garde pour {', '.join(low)}. À revoir avant tout conseil." if low else
            f"aucun bras n’en fait {DUE_GAP} de moins que le bras sans garde."), ""]
    return "\n".join(out), True


if __name__ == "__main__":
    try:
        if len(sys.argv) != 2:
            raise ValueError("usage: mast_compare.py RESULTS_ROOT")
        text, complete = report(sys.argv[1])
    except (OSError, ValueError, KeyError) as error:
        print(f"refused: {error}", file=sys.stderr)
        sys.exit(2)
    print(text, end="")
    sys.exit(0 if complete else 4)
