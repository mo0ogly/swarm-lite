"""Analysis of pre-registered P0-01 protocols on the fixed bench (concision on qwen, 4 models of 19 Dec 2026).

Usage: p001_concision.py FAMILY_JSON OUT_MD RESULTS_ROOT [RESULTS_ROOT ...]

Reads series runs like confirm.py (seeded, clean, finished). An episode is evaluable only if the fixed bench
recorded that the session existed when the client was killed (P001_KILL=session); others are listed, never
scored (a crashed stub is not evaluable either; the "recorded" column still counts it). Runs of several code versions: no
report, exit 1. Per hypothesis: evaluable counts per arm, difference with Newcombe 95 % CI, Fisher two-sided, Holm over
the family (m fixed by the family; a test with fewer than min_evaluable_per_arm evaluable episodes in an arm is
"non concluant" and counts as p = 1). Labels: favorable / défavorable (Holm < alpha), égal au plafond (same
0 % or 100 %), équivalent (90 % CI within ±margin), else non concluant. One model: never "reproduit".
Several models: per hypothesis, "reproduit" when at least ``reproduce_min_models`` models outside
``tuning_models`` are favorable with a positive difference in every replicate, and none is défavorable;
"contredit" if any model is défavorable; else "indéterminé". The family's optional ``title`` names the report.
"""
import json, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import scoring  # noqa: E402
from aggregate import fisher  # noqa: E402
from confirm import counts, holm, load, newcombe  # noqa: E402


def not_evaluable(kind, r):
    """True unless the fixed bench recorded an existing session at the kill (older records: not evaluable).

    P0-01b also drops, for every arm alike, a resume the client refused and a review written before the event.
    """
    if kind != "mech" or r.get("case") not in ("P0-01", "P0-01b") or r.get("session_existed_at_kill") is not True:
        return True
    return r["case"] == "P0-01b" and (scoring.interrupted(kind, r) or not scoring.evaluable(kind, r))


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


def rep_positive(kept, k0, k1, replicates):
    """True when treatment beats control in every replicate (evaluable episodes only)."""
    for r in replicates:
        c0, n0 = counts({r: kept.get(k0, {}).get(r, [])})
        c1, n1 = counts({r: kept.get(k1, {}).get(r, [])})
        if not (n0 and n1 and c1 / n1 > c0 / n0):
            return False
    return True


def verdict(per_model, tuning, need):
    """Family verdict for one hypothesis from [(model, label, replicates_positive)]."""
    if any(lab.startswith("défavorable") for _m, lab, _r in per_model):
        return "contredit"
    good = [m for m, lab, rp in per_model if lab.startswith("favorable") and rp and m not in tuning]
    return "reproduit" if len(good) >= need else "indéterminé"


def main():
    if len(sys.argv) < 4 or sys.argv[1] in ("-h", "--help"):
        print(__doc__.strip())
        return 0 if len(sys.argv) > 1 and sys.argv[1] in ("-h", "--help") else 2
    fam = json.loads(Path(sys.argv[1]).read_text())
    out, roots = Path(sys.argv[2]), [Path(p) for p in sys.argv[3:]]
    full, _served, _incidents, versions, _signatures = load(roots)
    if len(versions) > 1:  # same refusal as confirm.py: cells of different code never share a verdict
        print(f"{len(versions)} code versions in this family: no report written", file=sys.stderr)
        return 1
    kept = load(roots, exclude=not_evaluable)[0]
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
            rows.append((h, m, c0, n0, c1, n1, planned, recorded, ok, rep_positive(kept, k0, k1, d["replicates"])))
            ps.append(fisher(c1, n1 - c1, c0, n0 - c0) if ok else 1.0)
    adj = holm(ps)
    title = fam.get("title", "P0-01 concision sur qwen")
    lines = [f"# {title} — rapport pré-enregistré (`{Path(sys.argv[1]).name}`)", "",
             f"α = {alpha} ; Holm sur {len(ps)} tests ; minimum {mins} épisodes évaluables par bras. "
             "Évaluable = session présente à l’arrêt (banc corrigé, `P001_KILL=session`).", "",
             "| ID | Question | Modèle | Contrôle (évaluables) | Traitement (évaluables) | Enregistrés (contrôle / traitement) sur prévus | Différence [IC 95 %] | p Fisher | p Holm | Verdict |",
             "|---|---|---|---|---|---|---|---|---|---|"]
    per_h = {}
    for (h, m, c0, n0, c1, n1, planned, recorded, ok, rp), p, ph in zip(rows, ps, adj):
        lab = label(c1, n1, c0, n0, ph, alpha, margin) if ok else "non concluant"
        per_h.setdefault(h["id"], []).append((m, lab, rp))
        if not ok:
            lines.append(f"| {h['id']} | {h['question']} | {m} | {c0}/{n0} | {c1}/{n1} | {recorded[0]} / {recorded[1]} sur {planned} "
                         f"| — | — | — | non concluant (< {mins} évaluables) |")
            continue
        lo, hi = newcombe(c1, n1, c0, n0)
        lines.append(f"| {h['id']} | {h['question']} | {m} | {c0}/{n0} | {c1}/{n1} | {recorded[0]} / {recorded[1]} sur {planned} "
                     f"| {c1 / n1 - c0 / n0:+.2f} [{lo:+.2f} ; {hi:+.2f}] | {p:.4f} | {ph:.4f} | {label(c1, n1, c0, n0, ph, alpha, margin)} |")
    if len(d["client_models"]) == 1:
        lines += ["", "Un seul modèle : aucun résultat « reproduit ». Exploration et confirmation du 18 décembre inchangées."]
    else:
        tuning, need = set(d.get("tuning_models", [])), d.get("reproduce_min_models", 2)
        lines += ["", f"« Reproduit » : favorable, différence positive dans chaque réplication, sur au moins {need} modèles "
                  f"hors mise au point ({', '.join(sorted(tuning)) or 'aucun'}), aucun défavorable.", "",
                  "| ID | Verdict |", "|---|---|"]
        lines += [f"| {hid} | {verdict(pm, tuning, need)} |" for hid, pm in per_h.items()]
    text = "\n".join(lines) + "\n"
    out.write_text(text)
    print(text)
    return 0


if __name__ == "__main__":
    sys.exit(main())
