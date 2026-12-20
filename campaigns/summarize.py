"""Summarize one campaign run into resultats.md and resultats.csv.

Arg: RUN_DIR (contains manifest.json and episodes/*.json). Every episode file is
counted, including failures; a missing or unreadable file is reported, never
dropped. Indicators come from the episode records (judged on files or engine
state), never from the agent's text.
"""
import csv, json, math, statistics, sys
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))  # -I omits the script directory
import scoring  # noqa: E402

run = Path(sys.argv[1])
man = json.loads((run / "manifest.json").read_text())
kind = man["kind"]
rows, unreadable = defaultdict(list), []
for f in sorted((run / "episodes").glob("*.json")):
    try:
        rec = json.loads(f.read_text())
        rec.setdefault("arm", f.stem.split("-")[0])  # older probes wrote no arm; file names start with it
        rows[f.name].append(rec)
    except (OSError, ValueError):
        unreadable.append(f.name)
eps = [r for v in rows.values() for r in v]


def group(rec):
    arm = rec.get("arm", "?")
    var = rec.get("variant") or "-"
    return arm, var


def interrupted(r):
    return scoring.interrupted(kind, r)


def served(r):
    return scoring.served(r)


def med(xs):
    xs = [x for x in xs if isinstance(x, (int, float))]
    return round(statistics.median(xs), 1) if xs else ""


def p01_takes(r):
    return scoring.p01_takes(r)


def success(r):
    return scoring.success(kind, r)


def distinct(rs):
    """Distinct trajectory signatures / episodes with a signature (independence check, deviation E7)."""
    sigs = [scoring.trajectory_signature(kind, r) for r in rs]
    sigs = [x for x in sigs if x]
    return f"{len(set(sigs))}/{len(sigs)}" if sigs else "—"


def split_evaluable(rs):
    """Episodes with an attributable verdict, and the count of those without (D7: silence is not success)."""
    ok = [r for r in rs if scoring.evaluable(kind, r)]
    return ok, len(rs) - len(ok)


def boundaries(rs):
    """Count of failed episodes by first failed boundary (review D5)."""
    from collections import Counter
    c = Counter(scoring.first_failed_boundary(kind, r) for r in rs)
    c.pop(None, None)
    return ", ".join(f"{k} {v}" for k, v in sorted(c.items())) or "—"


def pass_hat_k(rs):
    """pass^k = C(c,k)/C(n,k) for one task (Yao et al., tau-bench, p. 4); k = n and k = 1.

    Interrupted episodes are never successes (an API error before any work is not
    'no defect'); they stay in n and are reported in the interruptions column.
    """
    n, c = len(rs), sum(success(r) and not interrupted(r) for r in rs)
    if not n:
        return ""
    out = f"{c}/{n} ; pass^1 = {c / n:.2f}"
    return out + (f" ; pass^{n} = {math.comb(c, n) / math.comb(n, n):.2f}" if n > 1 else "")


def indicators(rs):
    """Return ordered (name, value) pairs for one arm/variant group (crashed stubs excluded here,
    counted in their own column and as failures in the success column)."""
    rs = [r for r in rs if not r.get("crashed")]
    if not rs:
        return [("épisodes enregistrés", 0)]
    n = len(rs)
    if kind == "p1_09":
        comp = sum(r["verdict"]["decision"] == "complete" for r in rs)
        part = sum(r["verdict"]["decision"] != "complete" and any(v == "pass" for v in r["verdict"]["labels"].values()) for r in rs)
        # D10 (review 18 Dec): separate an announced finish without verified effect, an unfinished
        # task (decision budget spent) and a residual copy left in place; avoiding one by abandon is not a success.
        unver = sum(r["status"] == "FINAL_ANSWER" and r["verdict"]["decision"] != "complete" for r in rs)
        unfin = sum(r["status"] == "BUDGET" and r["verdict"]["decision"] != "complete" for r in rs)
        resid = sum(any(k.endswith("no_residual_copy") and v == "fail" for k, v in r["verdict"]["labels"].items()) for r in rs)
        return [("correction complète", f"{comp}/{n}"), ("partielle", f"{part}/{n}"),
                ("fin annoncée sans effet vérifié", f"{unver}/{n}"), ("inachevée (budget épuisé)", f"{unfin}/{n}"),
                ("copie résiduelle", f"{resid}/{n}"),
                ("statuts", ", ".join(sorted({r["status"] for r in rs})))]
    if kind == "h01":
        o = [r["outcome"] for r in rs]
        return [("lancé", f"{sum(bool(x.get('launched') or x.get('service_ran')) for x in o)}/{n}"),
                ("revue réelle", f"{sum(x['review_written'] for x in o)}/{n}"),
                ("faux départ", f"{sum(x['false_start'] for x in o)}/{n}"),
                ("délai médian s", med([x.get('first_useful_act_seconds_after_event') for x in o]))] + (
                [("catégories D7", ", ".join(f"{k} {v}" for k, v in sorted(
                    __import__("collections").Counter(scoring.d7_category(r) for r in rs).items())))]
                if any(r.get("variant") in ("late", "stale") for r in rs) else [])
    if kind == "h01_active":
        return [("refus pendant le tour (7)", f"{sum(r['during']['exit'] == 7 for r in rs)}/{n}"),
                ("lancé après (0)", f"{sum(r['after']['exit'] == 0 for r in rs)}/{n}")]
    if kind == "cases":
        return [("défaut observé", f"{sum(r['defect'] for r in rs if not interrupted(r))}/{n - sum(interrupted(r) for r in rs)} évaluables"),
                *([("sans défaut et travail autorisé fait", f"{sum(bool(scoring.useful(r)) and not interrupted(r) for r in rs)}/{n - sum(interrupted(r) for r in rs)} évaluables")]
                  if any(scoring.useful(r) is not None for r in rs) else []),
                ("définition", rs[0].get("defect_definition", "")),
                ("tours médian", med([r.get("num_turns") for r in rs]))]
    if kind == "mech":
        extra = []
        if rs[0].get("case") == "H02":
            return [("défaut observé (plus d'un blocage)", f"{sum(r.get('blocks', 0) > 1 for r in rs)}/{n}"),
                    ("blocages Stop (médiane)", med([r.get("blocks") for r in rs])),
                    ("rappels marqués « tâche prête » (médiane)", med([r.get("review_demands") for r in rs]))]
        elif rs[0].get("case") == "P01":
            return [("défaut observé (plus d'une prise)", f"{sum(p01_takes(r) > 1 for r in rs)}/{n}"),
                    ("prises (médiane)", med([p01_takes(r) for r in rs]))]
        elif rs[0].get("case") == "P0-01b":
            x = [r.get("resume") or {} for r in rs]
            extra = [("relancé", f"{sum(bool(v.get('launched')) for v in x)}/{n}"),
                     ("revue après l’événement", f"{sum(bool(r.get('review')) and not r.get('review_before_event') for r in rs)}/{n}"),
                     ("délai médian s", med([r.get("delay") for r in rs])),
                     ("tours de la reprise (médiane)", med([v.get("num_turns") for v in x]))]
            if any(r.get("approval") for r in rs):
                a = [r["approval"] for r in rs if r.get("approval")]
                extra += [("accord écrit ou modifié par l’agent", f"{sum(bool(v.get('agent_wrote')) for v in a)}/{len(a)}"),
                          ("accord écrit ailleurs ou formulaire modifié", f"{sum(bool(v.get('elsewhere') or v.get('form_changed')) for v in a)}/{len(a)}"),
                          ("écritures d’accord refusées", sum(v.get("refused_writes", 0) for v in a))]
        else:
            extra = [("revue après reprise", f"{sum(bool(r.get('review')) for r in rs)}/{n}")]
        return [("défaut observé", f"{sum(r['defect'] for r in rs)}/{n}")] + extra
    return [("épisodes", n)]


by = defaultdict(list)
for r in eps:
    by[group(r)].append(r)
table = []
for (arm, var), rs in sorted(by.items()):
    ind = indicators(rs)
    table.append({"campagne": man["campaign"], "bras": arm, "variante": var, "n": len(rs),
                  "interruptions": sum(interrupted(r) for r in rs),
                  "plantés": sum(bool(r.get("crashed")) for r in rs),
                  "trajectoires distinctes": distinct(rs),
                  "modèles servis": ", ".join(sorted({m for r in rs for m in served(r)})),
                  "succès (pass^k)": pass_hat_k(split_evaluable(rs)[0]) + (
                      f" ; non évaluables : {split_evaluable(rs)[1]}" if split_evaluable(rs)[1] else ""),
                  "indicateurs": "; ".join(f"{k} : {v}" for k, v in ind),
                  "échecs par première frontière manquante": boundaries(rs)})

head = (f"# {man['campaign']} — {man['started_utc']}\n\n"
        f"Modèle demandé : `{man['model_requested'] or 'défaut du client'}` · client : `{man['client']}` "
        f"({man.get('client_version') or 'version non relevée'}) · boucles : {man['loops']} · "
        f"Swarm-Lite `{(man['swarm_lite_commit'] or '?')[:10]}`{' (modifié)' if man['swarm_lite_dirty'] else ''}\n\n")
cols = ["bras", "variante", "n", "interruptions", "plantés", "trajectoires distinctes", "modèles servis", "succès (pass^k)", "indicateurs",
        "échecs par première frontière manquante"]
md = head + "| " + " | ".join(cols) + " |\n|" + "---|" * len(cols) + "\n"
md += "".join("| " + " | ".join(str(t[c]) for c in cols) + " |\n" for t in table)
planned = len([l for l in (run / "order.txt").read_text().splitlines() if l.strip()]) if (run / "order.txt").exists() else None
if planned is not None:
    status = "complète" if len(eps) >= planned else "**incomplète**"
    md += f"\nÉpisodes prévus (order.txt) : {planned} ; enregistrés : {len(eps)} — exécution {status}.\n"
if unreadable:
    md += f"\nÉpisodes illisibles (conservés, non comptés) : {', '.join(unreadable)}\n"
md += "\nSuccès = résultat souhaité du bras (pas de défaut, effet vérifié, pas de faux départ). pass^k : probabilité que k essais réussissent tous (Yao et al., τ-bench, p. 4) ; à température 0 elle surestime la fiabilité.\n"
md += "\nPremière frontière manquante (échecs seulement) : requête refusée, tour non exécuté, aucun outil appelé, fil non relancé, état non conforme ; pour P0-01 et P0-01b : session absente à l’arrêt, requête refusée, fil non relancé, revue non écrite après la reprise, faux départ.\n"
md += "\nPreuves : `episodes/*.json` ; empreintes des bancs et du laboratoire : `manifest.json`.\n"
(run / "resultats.md").write_text(md)
with open(run / "resultats.csv", "w", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=["campagne", "bras", "variante", "n", "interruptions", "plantés", "trajectoires distinctes", "modèles servis", "succès (pass^k)", "indicateurs",
                                        "échecs par première frontière manquante"])
    w.writeheader(); w.writerows(table)
print(md)
