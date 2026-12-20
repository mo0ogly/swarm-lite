"""Pool every clean run of every campaign into one cross-model table.

Usage: aggregate.py OUT_DIR RESULTS_ROOT [RESULTS_ROOT ...]

Writes OUT_DIR/AGREGAT.md and OUT_DIR/agregat.csv. A group is
(campaign, model requested, effort, Lite lab version, arm, variant): runs with a
different Lite lab code are never pooled together. Runs whose manifest reports
uncommitted changes (``swarm_lite_dirty``) are excluded and listed; unreadable
episodes are listed, never dropped silently. Success uses the same judges as
summarize.py (scoring.py); interrupted episodes stay in n and are not successes.

Statistics: Wilson 95 % interval per group; Fisher exact two-sided p for each
arm against the witness arm of the same campaign, model, effort, lab and
variant (witness = first of temoin, none, N, naive present). Runs still in progress
(no resultats.md yet) are skipped and listed. No correction for multiple
comparisons is applied: read p-values as descriptive, and confirm only the
hypotheses pre-registered in METHODOLOGY (confirmatory series, -s SEED).
"""
import csv, hashlib, json, math, sys
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))  # -I omits the script directory
import scoring  # noqa: E402

WITNESS = ("temoin", "none", "N", "naive")


def wilson(c, n, z=1.959964):
    """Wilson score interval for c successes out of n (n > 0)."""
    p = c / n
    d = 1 + z * z / n
    mid = (p + z * z / (2 * n)) / d
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return max(0.0, mid - half), min(1.0, mid + half)


def fisher(a, b, c, d):
    """Two-sided Fisher exact p for [[a, b], [c, d]] (sum of tables no more likely)."""
    r1, c1, n = a + b, a + c, a + b + c + d

    def prob(x):
        return math.comb(c1, x) * math.comb(n - c1, r1 - x) / math.comb(n, r1)
    obs = prob(a)
    lo, hi = max(0, r1 - (n - c1)), min(r1, c1)
    return min(1.0, sum(prob(x) for x in range(lo, hi + 1) if prob(x) <= obs * (1 + 1e-9)))


def lab_id(man):
    """Short digest of the Lite lab files actually run (empty if not recorded)."""
    lab = man.get("lab_sha256") or {}
    return hashlib.sha256(json.dumps(lab, sort_keys=True).encode()).hexdigest()[:8] if lab else "?"


def main():
    out, roots = Path(sys.argv[1]), [Path(p) for p in sys.argv[2:]]
    groups, runs, excluded, unreadable, pending, skipped = defaultdict(list), defaultdict(set), [], [], [], 0
    for root in roots:
        for mf in sorted(root.glob("*/*/manifest.json")):
            run = mf.parent
            man = json.loads(mf.read_text())
            if not (run / "resultats.md").exists():
                pending.append(str(run))
                continue
            if man.get("swarm_lite_dirty") is not False:
                excluded.append(str(run))
                continue
            kind = man["kind"]
            for ep in sorted((run / "episodes").glob("*.json")):
                try:
                    r = json.loads(ep.read_text())
                except (OSError, ValueError):
                    unreadable.append(str(ep))
                    continue
                r.setdefault("arm", ep.stem.split("-")[0])
                if not scoring.evaluable(kind, r):
                    skipped += 1
                    continue
                key = (man["campaign"], man.get("model_requested") or "default", man.get("effort_requested") or "-",
                       lab_id(man), r["arm"], r.get("variant") or "-")
                ok = scoring.success(kind, r) and not scoring.interrupted(kind, r)
                groups[key].append((ok, scoring.interrupted(kind, r)))
                runs[key].add(run.name)
    rows = []
    for key in sorted(groups):
        eps = groups[key]
        n, c, i = len(eps), sum(ok for ok, _ in eps), sum(it for _, it in eps)
        lo, hi = wilson(c, n)
        camp, model, effort, lab, arm, var = key
        base = next((w for w in WITNESS if (camp, model, effort, lab, w, var) in groups), None)
        p = ""
        if base and base != arm:
            b = groups[(camp, model, effort, lab, base, var)]
            cb = sum(ok for ok, _ in b)
            p = f"{fisher(c, n - c, cb, len(b) - cb):.3f}"
        rows.append(dict(campagne=camp, modele=model, effort=effort, lab=lab, bras=arm, variante=var,
                         executions=len(runs[key]), n=n, interruptions=i, succes=f"{c}/{n}",
                         taux=f"{c / n:.2f}", ic95=f"[{lo:.2f} ; {hi:.2f}]",
                         p_vs_temoin=p, temoin=base if base and base != arm else ""))
    out.mkdir(parents=True, exist_ok=True)
    with open(out / "agregat.csv", "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0]) if rows else ["campagne"])
        w.writeheader()
        w.writerows(rows)
    lines = ["# Agrégat des campagnes Swarm-Lite", "",
             "Une ligne par (campagne, modèle, effort, version du labo Lite, bras, variante). "
             "IC 95 % de Wilson ; p de Fisher exact bilatéral contre le témoin du même groupe, "
             "descriptif (aucune correction pour comparaisons multiples). Sources : " + ", ".join(map(str, roots)), ""]
    cols = ["campagne", "modele", "effort", "lab", "bras", "variante", "executions", "n", "interruptions",
            "succes", "taux", "ic95", "temoin", "p_vs_temoin"]
    lines += ["| " + " | ".join(cols) + " |", "|" + "---|" * len(cols)]
    lines += ["| " + " | ".join(str(r[c]) for c in cols) + " |" for r in rows]
    lines += ["", f"Exécutions exclues (arbre non propre) : {len(excluded)}"] + [f"- `{e}`" for e in excluded]
    lines += ["", f"Exécutions en cours, non comptées : {len(pending)}"] + [f"- `{e}`" for e in pending]
    if skipped:
        lines += ["", f"Épisodes non évaluables, non comptés : {skipped}"]
    lines += ["", f"Épisodes illisibles : {len(unreadable)}"] + [f"- `{e}`" for e in unreadable]
    (out / "AGREGAT.md").write_text("\n".join(lines) + "\n")
    print(f"{len(rows)} groups, {sum(r['n'] for r in rows)} episodes, {len(excluded)} runs excluded -> {out / 'AGREGAT.md'}")


if __name__ == "__main__":
    main()
