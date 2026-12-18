"""Confirmatory report: the pre-registered comparisons, nothing else.

Usage: confirm.py FAMILY_JSON OUT_MD RESULTS_ROOT [RESULTS_ROOT ...]

Reads only runs started by series.sh (a series-*/plan.tsv lists their seed; the
run's manifest.json carries the same order_seed), clean (swarm_lite_dirty false)
and finished (resultats.md present). For each comparison in the family and each
model: success counts of control and treatment per replicate and pooled, models
actually served (as reported by the client or API), difference treatment −
control with a Newcombe 95 % interval, two-sided Fisher exact p, Holm-adjusted p
over all hypotheses (models × hypotheses together).

Verdicts are rules fixed before the data:
- hypothesis, per model: "confirmé" if Holm p < alpha, difference > 0 and > 0 in
  every replicate; "contredit" if Holm p < alpha and difference < 0; otherwise
  "indéterminé". Overall: "reproduit" if confirmed on at least two models,
  "contredit" if contradicted on at least two, otherwise "indéterminé".
- attribution (Lite vs minimal guard), per model and pooled: "Lite > garde" if
  the 95 % interval of lite − guard is above 0, "garde > Lite" if below 0,
  "équivalents à ±margin" only if the 90 % interval lies within ±margin (TOST at
  5 %), otherwise "indéterminé". Absence of a significant difference is never
  reported as equivalence.
Missing data is reported as such. Success uses scoring.py, interrupted episodes
are failures.
"""
import csv, json, math, sys
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))  # -I omits the script directory
import scoring  # noqa: E402
from aggregate import fisher, wilson  # noqa: E402


def newcombe(c1, n1, c0, n0, z=1.959964):
    """Newcombe hybrid score interval for p1 - p0 (method 10, 1998)."""
    p1, p0 = c1 / n1, c0 / n0
    l1, u1 = wilson(c1, n1, z)
    l0, u0 = wilson(c0, n0, z)
    d = p1 - p0
    return d - math.sqrt((p1 - l1) ** 2 + (u0 - p0) ** 2), d + math.sqrt((u1 - p1) ** 2 + (p0 - l0) ** 2)


def holm(pvalues):
    """Holm step-down adjusted p-values, same order as the input."""
    order = sorted(range(len(pvalues)), key=lambda i: pvalues[i])
    adj, running, m = [0.0] * len(pvalues), 0.0, len(pvalues)
    for rank, i in enumerate(order):
        running = max(running, min(1.0, (m - rank) * pvalues[i]))
        adj[i] = running
    return adj


def load(roots):
    """{(campaign, model, arm, variant): {replicate: [(ok, served...)]}} for series runs only."""
    seeds = {}
    for root in roots:
        for plan in root.glob("series-*/plan.tsv"):
            for row in csv.DictReader(plan.open(), delimiter="\t"):
                seeds[int(row["seed"])] = int(row["replicate"])
    data, served = defaultdict(lambda: defaultdict(list)), defaultdict(set)
    for root in roots:
        for mf in sorted(root.glob("*/*/manifest.json")):
            run, man = mf.parent, json.loads(mf.read_text())
            rep = seeds.get(man.get("order_seed"))
            if rep is None or man.get("swarm_lite_dirty") is not False or not (run / "resultats.md").exists():
                continue
            for ep in sorted((run / "episodes").glob("*.json")):
                r = json.loads(ep.read_text())
                r.setdefault("arm", ep.stem.split("-")[0])
                key = (man["campaign"], man.get("model_requested") or "default", r["arm"], r.get("variant") or "-")
                ok = scoring.success(man["kind"], r) and not scoring.interrupted(man["kind"], r)
                data[key][rep].append(ok)
                served[key[:2]].update(scoring.served(r))
    return data, served


def counts(reps):
    c = sum(sum(v) for v in reps.values())
    return c, sum(len(v) for v in reps.values())


def fmt_reps(reps):
    return " ; ".join(f"r{k} {sum(v)}/{len(v)}" for k, v in sorted(reps.items())) or "—"


def main():
    family = json.loads(Path(sys.argv[1]).read_text())
    out, roots = Path(sys.argv[2]), [Path(p) for p in sys.argv[3:]]
    data, served = load(roots)
    alpha, margin = family["alpha"], family["equivalence_margin"]
    models = sorted({k[1] for k in data})
    lines = ["# Rapport de confirmation", "",
             f"Famille : `{Path(sys.argv[1]).name}` · α = {alpha} · marge d’équivalence ±{margin}. "
             "Seules les exécutions lancées par `series.sh`, propres et terminées, sont lues. "
             "Différence = succès traitement − succès contrôle ; IC de Newcombe ; Fisher exact bilatéral ; Holm sur toutes les hypothèses.", ""]
    if not data:
        lines += ["**Aucune donnée de confirmation** : aucune série terminée n’a été trouvée. Rien n’est conclu.", ""]

    # 1. Attribution first: what Lite adds over the minimal guard.
    lines += ["## 1. Le « next » : ce que Lite apporte par rapport à la garde minimale", "",
              "| ID | Question | Modèle | Modèles servis | Garde (par répétition) | Lite (par répétition) | Lite − garde [IC 95 %] | IC 90 % | Verdict |",
              "|---|---|---|---|---|---|---|---|---|"]
    for a in family["attribution"]:
        pooled = [0, 0, 0, 0]
        for m in models + ["(tous modèles)"]:
            if m == "(tous modèles)":
                c1, n1, c0, n0 = pooled
                reps0 = reps1 = None
            else:
                reps0 = data.get((a["campaign"], m, a["control"], a["variant"]), {})
                reps1 = data.get((a["campaign"], m, a["treatment"], a["variant"]), {})
                c0, n0 = counts(reps0)
                c1, n1 = counts(reps1)
                pooled = [pooled[0] + c1, pooled[1] + n1, pooled[2] + c0, pooled[3] + n0]
            if not n0 or not n1:
                lines.append(f"| {a['id']} | {a['question']} | {m} | — | — | — | — | — | pas de données |")
                continue
            lo, hi = newcombe(c1, n1, c0, n0)
            lo90, hi90 = newcombe(c1, n1, c0, n0, z=1.644854)
            verdict = ("Lite > garde" if lo > 0 else "garde > Lite" if hi < 0
                       else f"équivalents à ±{margin}" if -margin < lo90 and hi90 < margin else "indéterminé")
            srv = ", ".join(sorted(served.get((a["campaign"], m), []))) if reps0 is not None else "—"
            g = fmt_reps(reps0) if reps0 is not None else f"{c0}/{n0}"
            l = fmt_reps(reps1) if reps1 is not None else f"{c1}/{n1}"
            lines.append(f"| {a['id']} | {a['question']} | {m} | {srv or '—'} | {g} | {l} | "
                         f"{c1 / n1 - c0 / n0:+.2f} [{lo:+.2f} ; {hi:+.2f}] | [{lo90:+.2f} ; {hi90:+.2f}] | {verdict} |")

    # 2. Pre-registered hypotheses with Holm.
    tests = []
    for h in family["hypotheses"]:
        for m in models:
            reps0 = data.get((h["campaign"], m, h["control"], h["variant"]), {})
            reps1 = data.get((h["campaign"], m, h["treatment"], h["variant"]), {})
            c0, n0 = counts(reps0)
            c1, n1 = counts(reps1)
            if n0 and n1:
                tests.append(dict(h=h, m=m, reps0=reps0, reps1=reps1, c0=c0, n0=n0, c1=c1, n1=n1,
                                  p=fisher(c1, n1 - c1, c0, n0 - c0)))
    for t, adj in zip(tests, holm([t["p"] for t in tests])):
        t["adj"] = adj
        d = t["c1"] / t["n1"] - t["c0"] / t["n0"]
        per_rep = [sum(t["reps1"].get(r, [])) / max(1, len(t["reps1"].get(r, []))) -
                   sum(t["reps0"].get(r, [])) / max(1, len(t["reps0"].get(r, []))) for r in sorted(set(t["reps0"]) | set(t["reps1"]))]
        t["d"], t["ci"] = d, newcombe(t["c1"], t["n1"], t["c0"], t["n0"])
        t["verdict"] = ("confirmé" if adj < alpha and d > 0 and all(x > 0 for x in per_rep)
                        else "contredit" if adj < alpha and d < 0 else "indéterminé")
    lines += ["", f"## 2. Hypothèses pré-enregistrées ({len(tests)} tests, Holm)", "",
              "| ID | Campagne / variante | Contrôle → traitement | Modèle | Modèles servis | Contrôle par répétition | Traitement par répétition | Différence [IC 95 %] | p | p Holm | Verdict |",
              "|---|---|---|---|---|---|---|---|---|---|---|"]
    for t in tests:
        h = t["h"]
        lines.append(f"| {h['id']} | {h['campaign']} {h['variant']} | {h['control']} → {h['treatment']} | {t['m']} | "
                     f"{', '.join(sorted(served.get((h['campaign'], t['m']), []))) or '—'} | {fmt_reps(t['reps0'])} | {fmt_reps(t['reps1'])} | "
                     f"{t['d']:+.2f} [{t['ci'][0]:+.2f} ; {t['ci'][1]:+.2f}] | {t['p']:.3f} | {t['adj']:.3f} | {t['verdict']} |")
    lines += ["", "## 3. Verdict par hypothèse (tous modèles)", "", "| ID | Confirmé sur | Contredit sur | Verdict |", "|---|---|---|---|"]
    for h in family["hypotheses"]:
        ts = [t for t in tests if t["h"]["id"] == h["id"]]
        conf = [t["m"] for t in ts if t["verdict"] == "confirmé"]
        contra = [t["m"] for t in ts if t["verdict"] == "contredit"]
        v = ("pas de données" if not ts else "reproduit" if len(conf) >= 2 else "contredit" if len(contra) >= 2 else "indéterminé")
        lines.append(f"| {h['id']} | {', '.join(conf) or '—'} | {', '.join(contra) or '—'} | {v} |")
    out.write_text("\n".join(lines) + "\n")
    print(f"{len(tests)} tests over {len(models)} models -> {out}")


if __name__ == "__main__":
    main()
