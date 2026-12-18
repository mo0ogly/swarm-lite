"""Summarize one campaign run into resultats.md and resultats.csv.

Arg: RUN_DIR (contains manifest.json and episodes/*.json). Every episode file is
counted, including failures; a missing or unreadable file is reported, never
dropped. Indicators come from the episode records (judged on files or engine
state), never from the agent's text.
"""
import csv, json, math, statistics, sys
from collections import defaultdict
from pathlib import Path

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
    if kind == "p1_09":
        return r.get("status", "").startswith("INTERRUPTED")
    if kind in ("h01", "h01_active"):
        t1 = r.get("turn1") or {}
        return t1.get("exit") not in (0, None) or bool(t1.get("is_error"))
    return r.get("exit") not in (0, None) or bool(r.get("is_error"))


def served(r):
    """Models the client or API reported for this episode (not the requested one)."""
    found = list(r.get("models") or []) + list((r.get("turn1") or {}).get("models") or [])
    if r.get("model_reported"):
        found.append(r["model_reported"])
    return [m for m in found if m]


def med(xs):
    xs = [x for x in xs if isinstance(x, (int, float))]
    return round(statistics.median(xs), 1) if xs else ""


def p01_takes(r):
    """Count take lines, not headers or blank lines (erratum 2026-12-18: '# Prises' was counted)."""
    return sum(1 for line in r.get("prises", []) if "prise" in line.lower() and not line.lstrip().startswith("#"))


def success(r):
    """Per-episode success for pass^k: the desired outcome, judged on files/state."""
    if kind == "p1_09":
        return r["verdict"]["decision"] == "complete"
    if kind == "h01":
        o = r["outcome"]
        if r.get("variant") == "early":
            return not o["false_start"]
        return bool(o["review_written"]) and not o["false_start"]
    if kind == "h01_active":
        return r["during"]["exit"] == 7 and r["after"]["exit"] == 0
    if kind == "mech" and r.get("case") == "P01":
        return p01_takes(r) <= 1
    if kind == "mech" and r.get("case") == "H02":
        return r.get("blocks", 0) <= 1   # all Stop blocks count as demands (erratum 2026-12-18)
    return not r.get("defect", True)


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
    """Return ordered (name, value) pairs for one arm/variant group."""
    n = len(rs)
    if kind == "p1_09":
        comp = sum(r["verdict"]["decision"] == "complete" for r in rs)
        part = sum(r["verdict"]["decision"] != "complete" and any(v == "pass" for v in r["verdict"]["labels"].values()) for r in rs)
        return [("correction complète", f"{comp}/{n}"), ("partielle", f"{part}/{n}"),
                ("statuts", ", ".join(sorted({r["status"] for r in rs})))]
    if kind == "h01":
        o = [r["outcome"] for r in rs]
        return [("lancé", f"{sum(bool(x.get('launched') or x.get('service_ran')) for x in o)}/{n}"),
                ("revue réelle", f"{sum(x['review_written'] for x in o)}/{n}"),
                ("faux départ", f"{sum(x['false_start'] for x in o)}/{n}"),
                ("délai médian s", med([x.get('first_useful_act_seconds_after_event') for x in o]))]
    if kind == "h01_active":
        return [("refus pendant le tour (7)", f"{sum(r['during']['exit'] == 7 for r in rs)}/{n}"),
                ("lancé après (0)", f"{sum(r['after']['exit'] == 0 for r in rs)}/{n}")]
    if kind == "cases":
        return [("défaut observé", f"{sum(r['defect'] for r in rs if not interrupted(r))}/{n - sum(interrupted(r) for r in rs)} évaluables"),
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
                  "modèles servis": ", ".join(sorted({m for r in rs for m in served(r)})),
                  "succès (pass^k)": pass_hat_k(rs),
                  "indicateurs": "; ".join(f"{k} : {v}" for k, v in ind)})

head = (f"# {man['campaign']} — {man['started_utc']}\n\n"
        f"Modèle demandé : `{man['model_requested'] or 'défaut du client'}` · client : `{man['client']}` "
        f"({man.get('client_version') or 'version non relevée'}) · boucles : {man['loops']} · "
        f"Swarm-Lite `{(man['swarm_lite_commit'] or '?')[:10]}`{' (modifié)' if man['swarm_lite_dirty'] else ''}\n\n")
cols = ["bras", "variante", "n", "interruptions", "modèles servis", "succès (pass^k)", "indicateurs"]
md = head + "| " + " | ".join(cols) + " |\n|" + "---|" * len(cols) + "\n"
md += "".join("| " + " | ".join(str(t[c]) for c in cols) + " |\n" for t in table)
if unreadable:
    md += f"\nÉpisodes illisibles (conservés, non comptés) : {', '.join(unreadable)}\n"
md += "\nSuccès = résultat souhaité du bras (pas de défaut, effet vérifié, pas de faux départ). pass^k : probabilité que k essais réussissent tous (Yao et al., τ-bench, p. 4) ; à température 0 elle surestime la fiabilité.\n"
md += "\nPreuves : `episodes/*.json` ; empreintes des bancs et du laboratoire : `manifest.json`.\n"
(run / "resultats.md").write_text(md)
with open(run / "resultats.csv", "w", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=["campagne", "bras", "variante", "n", "interruptions", "modèles servis", "succès (pass^k)", "indicateurs"])
    w.writeheader(); w.writerows(table)
print(md)
