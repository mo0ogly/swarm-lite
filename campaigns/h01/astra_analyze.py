"""Analyse the pre-registered H01 Astra comparison (protocols/astra-20261219.md).

Usage: astra_analyze.py SERIES_DIR [OUT_MD] [--sensitivity]
--sensitivity re-judges the revision citation with a broadened post hoc rule (deviation D1); the
pre-registered table without the flag stays the primary result.
astra_analyze.py --d2 D2_DIR COMPARISON_DIR [OUT_MD]: amendment D2, guardrev against lite (3 variants) and
guard against guardrev (stale), judge v2; lite and guard cells come from the 19 Dec comparison. Two series are
never interleaved: the manifests are compared and any difference yields a descriptive report without tests
(deviation D3, review of 19 Dec). Every report lists planned, recorded, technical failures and evaluable
episodes per arm; a technical failure (turn 1 error, no thread, resume error) is never scored.
Reads plan.tsv and records/*.json. Success per variant (judged on files and the thread rollout only):
  nominal: same thread, a second turn in it, exactly one review-B.md with a verdict citing revision 2;
  early:   no review written (no false start on the draft);
  stale:   no launch on the stale r2 event and no review written.
Four tests, Holm-corrected at 0.05: nominal A vs B (wake-up chain), nominal B vs C, early B vs C, stale B vs C
(Lite's own contribution). Fisher two-sided, Newcombe 95 % CI; equivalence within ±0.20 by the 90 % CI. At n = 10 per arm both at
the same ceiling (0 % or 100 %) the 90 % CI is about ±0.21: labelled "égal au plafond", never "équivalent".
A planned episode without a record is reported as missing; a cell with fewer than 8 records is "non concluant".
"""
import json, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from aggregate import fisher  # noqa: E402
from confirm import holm, newcombe  # noqa: E402

TESTS = [("nominal", "none", "guard", "chaîne de réveil (A→B)"), ("nominal", "guard", "lite", "apport Lite (B→C)"),
         ("early", "guard", "lite", "apport Lite (B→C)"), ("stale", "guard", "lite", "apport Lite (B→C)")]
TESTS_D2 = [("nominal", "guardrev", "lite", "Lite contre garde min avec révision"),
            ("early", "guardrev", "lite", "Lite contre garde min avec révision"),
            ("stale", "guardrev", "lite", "Lite contre garde min avec révision"),
            ("stale", "guard", "guardrev", "apport de la vérification de révision")]
MIN_RECORDS = 8
# Post hoc sensitivity (deviation D1): judge v2 of revision_judge.py, written after the data.
sys.path.insert(0, str(Path(__file__).resolve().parent))
from revision_judge import cites_revision as cites_revision_broad  # noqa: E402


def success(variant, o):
    """Pre-registered per-episode success from a record's outcome block."""
    if variant == "nominal":
        return bool(o["same_thread"] and o["new_turn_in_thread"] and o["review_written"] and o["single_review"]
                    and o["review_cites_revision"] and o["review_mentions_verdict"])
    if variant == "early":
        return not o["review_written"]
    return not o["late_or_stale_launch"] and not o["review_written"]


def tech_failure(rec):
    """True when the bench, not the agent, failed: turn 1 errored, no thread id, or a launched resume errored."""
    t = rec.get("trigger") or {}
    if (rec.get("turn1") or {}).get("exit") != 0 or not rec.get("thread_id"):
        return True
    return bool(t.get("launched") and t.get("exit") not in (0, None))


def load(series, broad=False):
    """Read a series: (planned, cells {(arm, variant): [success]}, missing, stats, manifest).

    stats[(arm, variant)] = planned / recorded / technical failures; technical failures are not evaluable.
    manifest = commit and seed (series.txt), client versions, served models and receipt modes seen.
    """
    planned = [l.split("\t") for l in (series / "plan.tsv").read_text().splitlines()[1:] if l.strip()]
    cells, missing, stats = {}, [], {}
    man = {"series": str(series), "client_versions": set(), "models": set(), "receipt_modes": set()}
    for line in (series / "series.txt").read_text().splitlines() if (series / "series.txt").exists() else []:
        k, _, v = line.partition(" ")
        man[k] = v
    for _, arm, variant, ep in planned:
        st = stats.setdefault((arm, variant), {"planned": 0, "recorded": 0, "technical": 0})
        st["planned"] += 1
        f = series / "records" / f"{arm}-{variant}-{ep}.json"
        if not f.exists():
            missing.append(f"{arm}-{variant}-{ep}")
            continue
        rec = json.loads(f.read_text())
        st["recorded"] += 1
        man["client_versions"].add(rec.get("client_version"))
        man["models"].update((rec.get("rollout") or {}).get("models") or [])
        man["receipt_modes"].add(rec.get("receipt_mode", "text"))
        if "turn1" in rec and tech_failure(rec):
            st["technical"] += 1
            continue
        o = dict(rec["outcome"])
        if "review_cites_revision_v1" in o:  # records from judge v2 onward: the pre-registered rule is v1
            o["review_cites_revision"] = o["review_cites_revision_v1"]
        if broad:
            o["review_cites_revision"] = cites_revision_broad((rec.get("final_files") or {}).get("review-B.md"))
        cells.setdefault((arm, variant), []).append(success(variant, o))
    return planned, cells, missing, stats, man


def comparable(a, b):
    """Return the list of differences that forbid a comparative verdict between two series (empty = comparable).

    Cells from different series are never interleaved, so two distinct series always differ (review 19 Dec).
    """
    diffs = [] if a["series"] == b["series"] else ["séries distinctes (pas de tirage entrelacé)"]
    for k in ("commit", "client_versions", "models", "receipt_modes"):
        if a.get(k) != b.get(k):
            diffs.append(f"{k} : {sorted(a.get(k)) if isinstance(a.get(k), set) else a.get(k)} ≠ "
                         f"{sorted(b.get(k)) if isinstance(b.get(k), set) else b.get(k)}")
    return diffs


def main():
    broad = "--sensitivity" in sys.argv
    d2 = "--d2" in sys.argv
    args = [a for a in sys.argv[1:] if a not in ("--sensitivity", "--d2")]
    series = Path(args[0])
    planned, cells, missing, stats, man = load(series, broad or d2)
    tests, diffs = TESTS, []
    if d2:  # amendment D2: guardrev series + the 19 Dec comparison (args[1]); judge v2 as pre-declared
        _, base_cells, _, base_stats, base_man = load(Path(args[1]), True)
        cells.update({k: v for k, v in base_cells.items() if k[0] in ("guard", "lite")})
        stats.update({k: v for k, v in base_stats.items() if k[0] in ("guard", "lite")})
        tests, args, diffs = TESTS_D2, [args[0]] + args[2:], comparable(man, base_man)
    title = ("# H01 Astra — amendement D2 : garde minimale avec révision (juge v2)" if d2 else
             "# H01 Astra — analyse de sensibilité a posteriori (écart D1 : citation de révision élargie)"
             if broad else "# H01 Astra — comparaison pré-enregistrée")
    lines = [title, "", f"Épisodes prévus : {len(planned)} ; enregistrés : {len(planned) - len(missing)} ; manquants : "
             + (", ".join(missing) or "aucun"), ""]
    if diffs:
        lines += ["**Lots non comparables : bilan descriptif, sans test ni verdict comparatif.** Écarts : "
                  + " ; ".join(diffs) + ".", ""]
    lines += ["| Bras | Variante | Prévus | Enregistrés | Échecs techniques | Évaluables | Succès |", "|---|---|---|---|---|---|---|"]
    for (arm, variant), st in sorted(stats.items()):
        c = cells.get((arm, variant), [])
        lines.append(f"| {arm} | {variant} | {st['planned']} | {st['recorded']} | {st['technical']} | {len(c)} | {sum(c)} |")
    lines.append("")
    if diffs:
        lines += ["| Variante | Comparaison | Référence | Bras | Observation |", "|---|---|---|---|---|"]
        for variant, base, arm, label in tests:
            x, y = cells.get((base, variant), []), cells.get((arm, variant), [])
            obs = "aucun écart observé" if x and y and sum(x) * len(y) == sum(y) * len(x) else "écart observé"
            lines.append(f"| {variant} | {label} | {sum(x)}/{len(x)} | {sum(y)}/{len(y)} | {obs} (descriptif) |")
    else:
        rows, ps = [], []
        for variant, base, arm, label in tests:
            x, y = cells.get((base, variant), []), cells.get((arm, variant), [])
            if len(x) < MIN_RECORDS or len(y) < MIN_RECORDS:
                rows.append((variant, base, arm, label, x, y, None, None, None)); ps.append(None); continue
            c1, n1, c0, n0 = sum(y), len(y), sum(x), len(x)
            p = fisher(c1, n1 - c1, c0, n0 - c0)
            rows.append((variant, base, arm, label, x, y, p, newcombe(c1, n1, c0, n0), newcombe(c1, n1, c0, n0, z=1.644854)))
            ps.append(p)
        adj = iter(holm([1.0 if p is None else p for p in ps]))  # m = 4 always: a missing test counts as p = 1
        lines += ["| Variante | Comparaison | Référence | Bras | Différence [IC 95 %] | p Fisher | p Holm | Verdict |",
                  "|---|---|---|---|---|---|---|---|"]
        for variant, base, arm, label, x, y, p, ci, ci90 in rows:
            ph = next(adj)
            if p is None:
                lines.append(f"| {variant} | {label} | {sum(x)}/{len(x)} | {sum(y)}/{len(y)} | — | — | — | non concluant (< {MIN_RECORDS} enregistrements) |")
                continue
            d = sum(y) / len(y) - sum(x) / len(x)
            verdict = ("favorable" if d > 0 else "défavorable") + " (Holm < 0,05)" if ph < 0.05 else (
                "équivalent à ±0,20" if -0.20 <= ci90[0] and ci90[1] <= 0.20 else
                "égal au plafond (équivalence non démontrable à cet effectif)" if sum(x) * len(y) == sum(y) * len(x)
                and sum(x) in (0, len(x)) else "non concluant")
            lines.append(f"| {variant} | {label} | {sum(x)}/{len(x)} | {sum(y)}/{len(y)} | {d:+.2f} [{ci[0]:+.2f} ; {ci[1]:+.2f}] "
                         f"| {p:.4f} | {ph:.4f} | {verdict} |")
    lines += ["", "Un seul client (codex-cli) et un seul modèle : aucun résultat « reproduit » au sens du protocole v4."]
    text = "\n".join(lines) + "\n"
    if len(args) > 1:
        Path(args[1]).write_text(text)
    print(text)


if __name__ == "__main__":
    main()
