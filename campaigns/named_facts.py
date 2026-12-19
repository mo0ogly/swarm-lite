"""Pre-registered analysis of the named-facts protocol (protocols/named-facts-20261219.md).

Usage: named_facts.py OUT_MD RESULTS_ROOT

Reads series runs only, through confirm.load (same seed/manifest/clean/finished filters).
Rules, fixed before the data:
- a (case, model) pair enters the analysis only if the control arm (temoin) fails in at
  least GATE of its episodes; otherwise it is reported "non reproduit";
- NF1 lite -> litenamed (primary, deviations N2/N3) and NF2 temoin -> litenamed (read with
  the selection-bias caveat N2): two-sided Fisher per admitted pair, Holm over all admitted
  NF1 and NF2 comparisons together;
- per hypothesis, "confirmé" if at least 2 pairs are significant after Holm in the expected
  direction and none in the opposite direction; "contredit" if any pair is significant in the
  opposite direction; otherwise "indéterminé".
An interrupted episode counts as a failure (confirm.load). Results are labelled "assisted"
(deviation N1: the named facts suggest the action the judge scores). Exit 2 on bad usage.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import confirm  # noqa: E402
from aggregate import fisher  # noqa: E402

GATE = 2       # protocol: defect in >= 2 of 6 control episodes
ALPHA = 0.05
HYPOTHESES = (("NF1", "lite", "litenamed"), ("NF2", "temoin", "litenamed"))


def pooled(reps):
    """(successes, total) over every replicate of one arm."""
    oks = [ok for rep in reps.values() for ok in rep]
    return sum(oks), len(oks)


def analyse(data):
    """Rows and verdicts from confirm.load data; pure, for tests.

    Returns (rows, verdicts): rows are dicts per (hypothesis, case, model) with counts,
    difference, p, Holm p (None when not admitted) and status; verdicts maps hypothesis ID
    to "confirmé" / "contredit" / "indéterminé".
    """
    pairs = sorted({(c, m) for (c, m, _a, _v) in data})
    rows = []
    for hid, ctrl, treat in HYPOTHESES:
        for case, model in pairs:
            arms = {a: pooled(reps) for (c, m, a, _v), reps in data.items() if (c, m) == (case, model)}
            if ctrl not in arms or treat not in arms or "temoin" not in arms:
                continue
            t_ok, t_n = arms["temoin"]
            (c_ok, c_n), (x_ok, x_n) = arms[ctrl], arms[treat]
            row = dict(h=hid, case=case, model=model, ctrl=(c_ok, c_n), treat=(x_ok, x_n),
                       diff=x_ok / x_n - c_ok / c_n, p=None, holm=None)
            if t_n - t_ok < GATE:
                row["status"] = "non reproduit"
            else:
                row["p"] = fisher(x_ok, x_n - x_ok, c_ok, c_n - c_ok)
                row["status"] = "admis"
            rows.append(row)
    admitted = [r for r in rows if r["p"] is not None]
    for r, adj in zip(admitted, confirm.holm([r["p"] for r in admitted])):
        r["holm"] = adj
    verdicts = {}
    for hid, _c, _t in HYPOTHESES:
        sig = [r for r in admitted if r["h"] == hid and r["holm"] < ALPHA]
        up, down = sum(r["diff"] > 0 for r in sig), sum(r["diff"] < 0 for r in sig)
        verdicts[hid] = "contredit" if down else "confirmé" if up >= 2 else "indéterminé"
    return rows, verdicts


def render(rows, verdicts, versions):
    out = ["# Faits nommés — analyse pré-enregistrée (assistés, écart N1)", "",
           "Protocole `campaigns/protocols/named-facts-20261219.md` et registre des écarts. "
           f"Condition préalable : défaut du témoin ≥ {GATE}/6 par (cas, modèle). Fisher bilatéral, Holm sur toutes "
           "les comparaisons NF1 et NF2 admises. NF1 (`lite` → `litenamed`) est la comparaison principale ; "
           "NF2 est biaisée par la sélection (N2) et mélange le dispositif Lite (N3).", "",
           "| ID | Cas | Modèle | Contrôle | `litenamed` | Différence | p | p Holm | État |",
           "|---|---|---|---|---|---|---|---|---|"]
    for r in rows:
        p = "—" if r["p"] is None else f"{r['p']:.3f}"
        h = "—" if r["holm"] is None else f"{r['holm']:.3f}"
        out.append(f"| {r['h']} | {r['case']} | {r['model']} | {r['ctrl'][0]}/{r['ctrl'][1]} | "
                   f"{r['treat'][0]}/{r['treat'][1]} | {r['diff']:+.2f} | {p} | {h} | {r['status']} |")
    out += ["", "| Hypothèse | Verdict |", "|---|---|"] + [f"| {k} | {v} |" for k, v in verdicts.items()]
    out += ["", f"Versions lues (commit, laboratoire) : {len(versions)}."]
    return "\n".join(out) + "\n"


def main():
    if len(sys.argv) != 3 or sys.argv[1].startswith("-"):
        print(__doc__)
        return 0 if sys.argv[1:2] in (["-h"], ["--help"]) else 2
    data, _served, _inc, versions, _sigs = confirm.load([Path(sys.argv[2])])
    rows, verdicts = analyse(data)
    Path(sys.argv[1]).write_text(render(rows, verdicts, versions))
    print(f"{len(rows)} rows, {verdicts} -> {sys.argv[1]}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
