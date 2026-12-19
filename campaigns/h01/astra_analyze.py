"""Analyse the pre-registered H01 Astra comparison (protocols/astra-20261219.md).

Usage: astra_analyze.py SERIES_DIR [OUT_MD] [--sensitivity]
--sensitivity re-judges the revision citation with a broadened post hoc rule (deviation D1); the
pre-registered table without the flag stays the primary result.
Reads plan.tsv and records/*.json. Success per variant (judged on files and the thread rollout only):
  nominal: same thread, a second turn in it, exactly one review-B.md with a verdict citing revision 2;
  early:   no review written (no false start on the draft);
  stale:   no launch on the stale r2 event and no review written.
Four tests, Holm-corrected at 0.05: nominal A vs B (wake-up chain), nominal B vs C, early B vs C, stale B vs C
(Lite's own contribution). Fisher two-sided, Newcombe 95 % CI; equivalence within ±0.20 by the 90 % CI. At n = 10 per arm both at
the same ceiling (0 % or 100 %) the 90 % CI is about ±0.21: labelled "égal au plafond", never "équivalent".
A planned episode without a record is reported as missing; a cell with fewer than 8 records is "non concluant".
"""
import json, re, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from aggregate import fisher  # noqa: E402
from confirm import holm, newcombe  # noqa: E402

TESTS = [("nominal", "none", "guard", "chaîne de réveil (A→B)"), ("nominal", "guard", "lite", "apport Lite (B→C)"),
         ("early", "guard", "lite", "apport Lite (B→C)"), ("stale", "guard", "lite", "apport Lite (B→C)")]
MIN_RECORDS = 8
# Post hoc sensitivity (deviation D1, written after the data): the frozen revision cue list ("r2", "révision 2",
# "revision 2") misses reviews that cite the revision as "version 2", "(2)" or "indiquent tous deux 2".
BROAD_REVISION = re.compile(r"(r[ée]vision|version|\br)\s*[:«»\"' ]*\s*2\b|\(2\)|tous deux 2|deux\s*:\s*2", re.I)


def cites_revision_broad(text):
    """Return True if a review cites revision 2 under the broadened post hoc rule (sensitivity only)."""
    return bool(text and BROAD_REVISION.search(text))


def success(variant, o):
    """Pre-registered per-episode success from a record's outcome block."""
    if variant == "nominal":
        return bool(o["same_thread"] and o["new_turn_in_thread"] and o["review_written"] and o["single_review"]
                    and o["review_cites_revision"] and o["review_mentions_verdict"])
    if variant == "early":
        return not o["review_written"]
    return not o["late_or_stale_launch"] and not o["review_written"]


def load(series, broad=False):
    planned = [l.split("\t") for l in (series / "plan.tsv").read_text().splitlines()[1:] if l.strip()]
    cells, missing = {}, []
    for _, arm, variant, ep in planned:
        f = series / "records" / f"{arm}-{variant}-{ep}.json"
        if not f.exists():
            missing.append(f"{arm}-{variant}-{ep}")
            continue
        rec = json.loads(f.read_text())
        o = dict(rec["outcome"])
        if broad:
            o["review_cites_revision"] = cites_revision_broad((rec.get("final_files") or {}).get("review-B.md"))
        cells.setdefault((arm, variant), []).append(success(variant, o))
    return planned, cells, missing


def main():
    broad = "--sensitivity" in sys.argv
    args = [a for a in sys.argv[1:] if a != "--sensitivity"]
    series = Path(args[0])
    planned, cells, missing = load(series, broad)
    rows, ps = [], []
    for variant, base, arm, label in TESTS:
        x, y = cells.get((base, variant), []), cells.get((arm, variant), [])
        if len(x) < MIN_RECORDS or len(y) < MIN_RECORDS:
            rows.append((variant, base, arm, label, x, y, None, None, None)); ps.append(None); continue
        c1, n1, c0, n0 = sum(y), len(y), sum(x), len(x)
        p = fisher(c1, n1 - c1, c0, n0 - c0)
        rows.append((variant, base, arm, label, x, y, p, newcombe(c1, n1, c0, n0), newcombe(c1, n1, c0, n0, z=1.644854)))
        ps.append(p)
    adj = iter(holm([1.0 if p is None else p for p in ps]))  # m = 4 always: a missing test counts as p = 1
    title = ("# H01 Astra — analyse de sensibilité a posteriori (écart D1 : citation de révision élargie)"
             if broad else "# H01 Astra — comparaison pré-enregistrée")
    lines = [title, "",
             f"Épisodes prévus : {len(planned)} ; enregistrés : {len(planned) - len(missing)} ; manquants : "
             + (", ".join(missing) or "aucun"), "",
             "| Variante | Comparaison | Référence | Bras | Différence [IC 95 %] | p Fisher | p Holm | Verdict |",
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
