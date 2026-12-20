"""Confirmatory report: the pre-registered comparisons, nothing else.

Usage: confirm.py FAMILY_JSON OUT_MD RESULTS_ROOT [RESULTS_ROOT ...]

Reads only runs started by series.sh (a series-*/plan.tsv lists their seed; the
run's manifest.json carries the same order_seed), clean (swarm_lite_dirty false)
and finished (resultats.md present). For each comparison in the family and each
model: success counts of control and treatment per replicate and pooled, models
actually served (as reported by the client or API), difference treatment −
control with a Newcombe 95 % interval, two-sided Fisher exact p, Holm-adjusted p
over the full declared family only once every planned cell is complete.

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
are failures. Pooled attribution is descriptive, not a stratified test.

Protocol rules enforced as written (scientific review, 19 Dec 2026):
- "tuning_models" (family JSON): the resume message was tuned on those models; generalisation is
  judged on the others, so "reproduit" needs >= 2 confirmations among non-tuning models.
- One code version per family (protocol: the Lite version is the commit that contains the protocol):
  runs with different commits or lab hashes make the family "versions de code multiples", no verdict.
- Transport incidents (request refused before any model turn) stay failures in n (v4 completeness)
  and are reported apart, per cell, with the sensitivity of excluding them left to the reader.
- Seeds are matched within a series when manifests carry "series_id" (older runs: seed only).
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


def transport_incident(kind, r):
    """Request refused before any model turn (P1-09 INTERRUPTED_TRANSPORT without decision)."""
    return kind == "p1_09" and r.get("status") == "INTERRUPTED_TRANSPORT" and not r.get("decisions")


def load(roots, exclude=None):
    """Series runs only: (data, served, incidents, versions, signatures).

    data: {(campaign, model, arm, variant): {replicate: [ok...]}}; incidents: same keys, count of
    transport incidents; versions: set of (commit, lab hash) of the runs read. exclude(kind, record) -> bool
    drops an episode before scoring (sensitivity analyses only; the pre-registered report passes None).
    """
    seeds = {}
    for root in roots:
        for plan in root.glob("series-*/plan.tsv"):
            series = plan.parent.name
            for row in csv.DictReader(plan.open(), delimiter="\t"):
                cell = (int(row["replicate"]), row["model"], row["campaign"].split("=", 1)[0])
                seeds[(series, int(row["seed"]))] = cell
                seeds.setdefault((None, int(row["seed"])), cell)
    data, served = defaultdict(lambda: defaultdict(list)), defaultdict(set)
    incidents, versions = defaultdict(int), set()
    signatures = defaultdict(list)
    seen, ambiguous = set(), set()
    for root in roots:
        for mf in sorted(root.glob("*/*/manifest.json")):
            run, man = mf.parent, json.loads(mf.read_text())
            cell = seeds.get((man.get("series_id"), man.get("order_seed")))
            if cell is None or man.get("swarm_lite_dirty") is not False or not (run / "resultats.md").exists():
                continue
            rep, model, campaign = cell
            if (man["campaign"], man.get("model_requested")) != (campaign, model):
                continue
            if cell in seen:
                ambiguous.add(cell)
                continue
            seen.add(cell)
            versions.add((man.get("swarm_lite_commit"), json.dumps(man.get("lab_sha256") or {}, sort_keys=True)))
            for ep in sorted((run / "episodes").glob("*.json")):
                r = json.loads(ep.read_text())
                r.setdefault("arm", ep.stem.split("-")[0])
                if exclude and exclude(man["kind"], r):
                    continue
                key = (man["campaign"], man.get("model_requested") or "default", r["arm"], r.get("variant") or "-")
                ok = scoring.success(man["kind"], r) and not scoring.interrupted(man["kind"], r)
                data[key][rep].append(ok)
                incidents[key] += transport_incident(man["kind"], r)
                signatures[key].append(scoring.trajectory_signature(man["kind"], r))
                served[key[:2]].update(scoring.served(r))
    for key, reps in data.items():
        campaign, model = key[:2]
        for rep in tuple(reps):
            if (rep, model, campaign) in ambiguous:
                del reps[rep]
    return data, served, incidents, versions, signatures


def distinct(sigs):
    """Distinct trajectory signatures / episodes with one (deviation E7: near-identical runs at temperature 0)."""
    sigs = [x for x in sigs if x]
    return f"{len(set(sigs))}/{len(sigs)}" if sigs else "—"


def counts(reps):
    c = sum(sum(v) for v in reps.values())
    return c, sum(len(v) for v in reps.values())


def fmt_reps(reps):
    return " ; ".join(f"r{k} {sum(v)}/{len(v)}" for k, v in sorted(reps.items())) or "—"


def complete(reps, replicates, n_per_arm):
    return set(reps) == set(replicates) and all(len(reps[r]) == n_per_arm for r in replicates)


def power_note(n, first):
    """What the first Holm rank can detect with n episodes per arm: smallest treatment count against a control at 0.

    The wording for 10 episodes is the one of the published 34-test report, kept as it was.
    """
    if n == 10 and first < 0.002:
        return "un contrôle à 0/10 demande environ 8/10 au traitement, un contrôle ≥ 3/10 ne peut rien confirmer"
    need = next((k for k in range(1, n + 1) if fisher(k, n - k, 0, n) < first), None)
    return (f"un contrôle à 0/{n} demande au moins {need}/{n} au traitement" if need
            else f"même 0/{n} contre {n}/{n} ne peut rien confirmer")


def main():
    if len(sys.argv) < 4 or sys.argv[1] in ("-h", "--help"):
        print(__doc__.strip())  # usage, never a traceback on a missing argument or an option
        return 0 if len(sys.argv) > 1 and sys.argv[1] in ("-h", "--help") else 2
    family = json.loads(Path(sys.argv[1]).read_text())
    out, roots = Path(sys.argv[2]), [Path(p) for p in sys.argv[3:]]
    data, served, incidents, versions, signatures = load(roots)
    tuning = set(family["design"].get("tuning_models", []))
    alpha, margin = family["alpha"], family["equivalence_margin"]
    design = family["design"]
    models, api_models = design["client_models"], design["api_models"]
    replicates, n_per_arm = design["replicates"], design["episodes_per_arm_per_replicate"]
    if not models or len(set(models)) != len(models) or len(set(api_models)) != len(api_models):
        raise SystemExit("Invalid pre-registered model roster")
    if len(replicates) < 2 or len(set(replicates)) != len(replicates) or n_per_arm < 1:
        raise SystemExit("Invalid pre-registered replication or sample size")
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
        all_complete = True
        for m in models + ["(tous modèles)"]:
            if m == "(tous modèles)":
                if not all_complete:
                    lines.append(f"| {a['id']} | {a['question']} | {m} | — | — | — | — | — | données incomplètes |")
                    continue
                c1, n1, c0, n0 = pooled
                reps0 = reps1 = None
            else:
                reps0 = data.get((a["campaign"], m, a["control"], a["variant"]), {})
                reps1 = data.get((a["campaign"], m, a["treatment"], a["variant"]), {})
                c0, n0 = counts(reps0)
                c1, n1 = counts(reps1)
                if not (complete(reps0, replicates, n_per_arm) and complete(reps1, replicates, n_per_arm)):
                    all_complete = False
                    lines.append(f"| {a['id']} | {a['question']} | {m} | — | {fmt_reps(reps0)} | "
                                 f"{fmt_reps(reps1)} | — | — | données incomplètes |")
                    continue
                pooled = [pooled[0] + c1, pooled[1] + n1, pooled[2] + c0, pooled[3] + n0]
            lo, hi = newcombe(c1, n1, c0, n0)
            lo90, hi90 = newcombe(c1, n1, c0, n0, z=1.644854)
            verdict = ("Lite > garde" if lo > 0 else "garde > Lite" if hi < 0
                       else f"équivalents à ±{margin}" if -margin < lo90 and hi90 < margin else "indéterminé")
            if reps0 is None:
                verdict = "descriptif, non stratifié"
            srv = ", ".join(sorted(served.get((a["campaign"], m), []))) if reps0 is not None else "—"
            g = fmt_reps(reps0) if reps0 is not None else f"{c0}/{n0}"
            l = fmt_reps(reps1) if reps1 is not None else f"{c1}/{n1}"
            lines.append(f"| {a['id']} | {a['question']} | {m} | {srv or '—'} | {g} | {l} | "
                         f"{c1 / n1 - c0 / n0:+.2f} [{lo:+.2f} ; {hi:+.2f}] | [{lo90:+.2f} ; {hi90:+.2f}] | {verdict} |")

    # 2. Pre-registered hypotheses with Holm.
    tests, missing = [], []
    expected = 0
    for h in family["hypotheses"]:
        roster = api_models if h["campaign"] == "P1-09" else models
        if not roster:
            missing.append((h, "liste API non figée", {}, {}))
        for m in roster:
            expected += 1
            reps0 = data.get((h["campaign"], m, h["control"], h["variant"]), {})
            reps1 = data.get((h["campaign"], m, h["treatment"], h["variant"]), {})
            c0, n0 = counts(reps0)
            c1, n1 = counts(reps1)
            if not (complete(reps0, replicates, n_per_arm) and complete(reps1, replicates, n_per_arm)):
                missing.append((h, m, reps0, reps1))
                continue
            tests.append(dict(h=h, m=m, reps0=reps0, reps1=reps1, c0=c0, n0=n0, c1=c1, n1=n1,
                              p=fisher(c1, n1 - c1, c0, n0 - c0)))
    multi_version = len(versions) > 1
    family_complete = bool(expected) and not missing and not multi_version
    adjusted = holm([t["p"] for t in tests]) if family_complete else [None] * len(tests)
    for t, adj in zip(tests, adjusted):
        t["adj"] = adj
        d = t["c1"] / t["n1"] - t["c0"] / t["n0"]
        per_rep = [sum(t["reps1"][r]) / n_per_arm - sum(t["reps0"][r]) / n_per_arm for r in replicates]
        t["d"], t["ci"] = d, newcombe(t["c1"], t["n1"], t["c0"], t["n0"])
        t["verdict"] = ("famille incomplète" if adj is None
                        else "confirmé" if adj < alpha and d > 0 and all(x > 0 for x in per_rep)
                        else "contredit" if adj < alpha and d < 0 else "indéterminé")
    lines += ["", f"## 2. Hypothèses pré-enregistrées ({len(tests)}/{expected} contrastes complets)", "",
              "Holm appliqué à la famille complète." if family_complete else
              ("**Versions de code multiples dans la famille** (" + str(len(versions)) + ") : aucun p de Holm ni verdict "
               "confirmatoire (le protocole fixe une seule version de Lite)." if multi_version else
               "**Données incomplètes : aucun p de Holm ni verdict confirmatoire.** "
               "Les p bruts des cellules complètes sont descriptifs."), "",
              f"Puissance : avec {n_per_arm * len(replicates)} essais par bras et Holm sur {expected} tests, le premier rang "
              f"exige p < {alpha / max(expected, 1):.5f} ; {power_note(n_per_arm * len(replicates), alpha / max(expected, 1))}. « Indéterminé » signifie souvent puissance insuffisante, pas absence d’effet. "
              "Trajectoires distinctes : nombre de chemins d’action différents parmi les épisodes d’un bras ; quand il est bas "
              "(température 0), les essais ne sont pas indépendants et le p de Fisher surestime la preuve (écart E7).", "",
              "| ID | Campagne / variante | Contrôle → traitement | Modèle | Modèles servis | Contrôle par répétition | Traitement par répétition | Incidents de transport (contrôle / traitement) | Trajectoires distinctes (contrôle / traitement) | Différence [IC 95 %] | p | p Holm | Verdict |",
              "|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for t in tests:
        h = t["h"]
        adj_display = "—" if t["adj"] is None else f"{t['adj']:.3f}"
        lines.append(f"| {h['id']} | {h['campaign']} {h['variant']} | {h['control']} → {h['treatment']} | {t['m']} | "
                     f"{', '.join(sorted(served.get((h['campaign'], t['m']), []))) or '—'} | {fmt_reps(t['reps0'])} | {fmt_reps(t['reps1'])} | "
                     f"{incidents[(h['campaign'], t['m'], h['control'], h['variant'])]} / {incidents[(h['campaign'], t['m'], h['treatment'], h['variant'])]} | "
                     f"{distinct(signatures[(h['campaign'], t['m'], h['control'], h['variant'])])} / {distinct(signatures[(h['campaign'], t['m'], h['treatment'], h['variant'])])} | "
                     f"{t['d']:+.2f} [{t['ci'][0]:+.2f} ; {t['ci'][1]:+.2f}] | {t['p']:.3f} | {adj_display} | {t['verdict']} |")
    for h, m, reps0, reps1 in missing:
        lines.append(f"| {h['id']} | {h['campaign']} {h['variant']} | {h['control']} → {h['treatment']} | {m} | "
                     f"— | {fmt_reps(reps0)} | {fmt_reps(reps1)} | — | — | — | — | — | données incomplètes |")
    lines += ["", "## 3. Verdict par hypothèse (tous modèles)", "",
              "« Reproduit » exige au moins deux confirmations parmi les modèles hors mise au point "
              f"({', '.join(sorted(tuning)) or 'aucun'} exclu{'s' if len(tuning) > 1 else ''} de ce décompte, protocole v4). "
              "Les contradictions sont listées à côté du verdict.", "",
              "| ID | Confirmé sur | dont hors mise au point | Contredit sur | Verdict |", "|---|---|---|---|---|"]
    for h in family["hypotheses"]:
        ts = [t for t in tests if t["h"]["id"] == h["id"]]
        conf = [t["m"] for t in ts if t["verdict"] == "confirmé"]
        conf_gen = [m for m in conf if m not in tuning]
        contra = [t["m"] for t in ts if t["verdict"] == "contredit"]
        v = ("famille incomplète" if not family_complete else "pas de données" if not ts
             else "reproduit" if len(conf_gen) >= 2 else "contredit" if len(contra) >= 2 else "indéterminé")
        lines.append(f"| {h['id']} | {', '.join(conf) or '—'} | {', '.join(conf_gen) or '—'} | {', '.join(contra) or '—'} | {v} |")
    out.write_text("\n".join(lines) + "\n")
    print(f"{len(tests)} tests over {len(models)} models -> {out}")


if __name__ == "__main__":
    sys.exit(main())
