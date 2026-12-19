"""Analysis of the pre-registered P0-01 concision protocol on qwen (protocols/p001-concision-qwen-20261219.md).

Usage: p001_concision.py FAMILY_JSON OUT_MD RESULTS_ROOT [RESULTS_ROOT ...]

Reads series runs like confirm.py (seeded, clean, finished). An episode is evaluable only if the fixed bench
recorded that the session existed when the client was killed (P001_KILL=session); others are listed, never
scored. Per hypothesis: evaluable counts per arm, difference with Newcombe 95 % CI, Fisher two-sided, Holm over
the family (m fixed by the family; a test with fewer than min_evaluable_per_arm evaluable episodes in an arm is
"non concluant" and counts as p = 1). Labels: favorable / défavorable (Holm < alpha), égal au plafond (same
0 % or 100 %), équivalent (90 % CI within ±margin), else non concluant. One model: never "reproduit".
"""
import json, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from aggregate import fisher  # noqa: E402
from confirm import counts, holm, load, newcombe  # noqa: E402


def not_evaluable(kind, r):
    """True unless the fixed bench recorded an existing session at the kill (older records: not evaluable)."""
    return not (kind == "mech" and r.get("case") == "P0-01" and r.get("session_existed_at_kill") is True)


def label(c1, n1, c0, n0, ph, alpha, margin):
    """Pre-registered verdict label for one hypothesis."""
    d = c1 / n1 - c0 / n0
    if ph < alpha:
        return ("favorable" if d > 0 else "défavorable") + f" (Holm < {alpha})"
    lo, hi = newcombe(c1, n1, c0, n0, z=1.644854)
    if -margin <= lo and hi <= margin:
        return f"équivalent à ±{margin}"
    if c1 * n0 == c0 * n1 and c0 in (0, n0):
        return "égal au plafond (équivalence non démontrable à cet effectif)"
    return "non concluant"


def main():
    if len(sys.argv) < 4 or sys.argv[1] in ("-h", "--help"):
        print(__doc__.strip())
        return 0 if len(sys.argv) > 1 and sys.argv[1] in ("-h", "--help") else 2
    fam = json.loads(Path(sys.argv[1]).read_text())
    out, roots = Path(sys.argv[2]), [Path(p) for p in sys.argv[3:]]
    full, kept = load(roots)[0], load(roots, exclude=not_evaluable)[0]
    d, alpha, margin = fam["design"], fam["alpha"], fam["equivalence_margin"]
    mins = d["min_evaluable_per_arm"]
    rows, ps = [], []
    for h in fam["hypotheses"]:
        for m in d["client_models"]:
            k0, k1 = (h["campaign"], m, h["control"], h["variant"]), (h["campaign"], m, h["treatment"], h["variant"])
            (c0, n0), (c1, n1) = counts(kept.get(k0, {})), counts(kept.get(k1, {}))
            planned = len(d["replicates"]) * d["episodes_per_arm_per_replicate"]
            recorded = (counts(full.get(k0, {}))[1], counts(full.get(k1, {}))[1])
            ok = n0 >= mins and n1 >= mins
            rows.append((h, m, c0, n0, c1, n1, planned, recorded, ok))
            ps.append(fisher(c1, n1 - c1, c0, n0 - c0) if ok else 1.0)
    adj = holm(ps)
    lines = [f"# P0-01 concision sur qwen — rapport pré-enregistré (`{Path(sys.argv[1]).name}`)", "",
             f"α = {alpha} ; Holm sur {len(ps)} tests ; minimum {mins} épisodes évaluables par bras. "
             "Évaluable = session présente à l’arrêt (banc corrigé, `P001_KILL=session`).", "",
             "| ID | Question | Modèle | Contrôle (évaluables) | Traitement (évaluables) | Enregistrés (contrôle / traitement) sur prévus | Différence [IC 95 %] | p Fisher | p Holm | Verdict |",
             "|---|---|---|---|---|---|---|---|---|---|"]
    for (h, m, c0, n0, c1, n1, planned, recorded, ok), p, ph in zip(rows, ps, adj):
        if not ok:
            lines.append(f"| {h['id']} | {h['question']} | {m} | {c0}/{n0} | {c1}/{n1} | {recorded[0]} / {recorded[1]} sur {planned} "
                         f"| — | — | — | non concluant (< {mins} évaluables) |")
            continue
        lo, hi = newcombe(c1, n1, c0, n0)
        lines.append(f"| {h['id']} | {h['question']} | {m} | {c0}/{n0} | {c1}/{n1} | {recorded[0]} / {recorded[1]} sur {planned} "
                     f"| {c1 / n1 - c0 / n0:+.2f} [{lo:+.2f} ; {hi:+.2f}] | {p:.4f} | {ph:.4f} | {label(c1, n1, c0, n0, ph, alpha, margin)} |")
    lines += ["", "Un seul modèle : aucun résultat « reproduit ». Exploration et confirmation du 18 décembre inchangées."]
    text = "\n".join(lines) + "\n"
    out.write_text(text)
    print(text)
    return 0


if __name__ == "__main__":
    sys.exit(main())
