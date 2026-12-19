"""Post hoc sensitivity E8 for the confirmation family: P0-01 episodes whose first session never existed.

Usage: sensitivity_e8.py FAMILY_JSON OUT_MD RESULTS_ROOT [RESULTS_ROOT ...]

P0-01 kills the client 4 s after launch, then resumes that session. When the client had not yet persisted
the session (no transcript captured), there is nothing to resume: the episode fails whatever the arm. Such
episodes are a failed precondition of the bench, not an outcome. This report re-counts the P0-01 hypotheses
of the family with them excluded, descriptively: per model and replicate counts, difference with Newcombe
95 % CI and uncorrected Fisher p. It gives no verdict; confirm.py's pre-registered report stays primary.
"""
import json, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from aggregate import fisher  # noqa: E402
from confirm import counts, fmt_reps, load, newcombe  # noqa: E402


def unstarted(kind, r):
    """True for a P0-01 episode whose killed first session left no transcript (nothing to resume)."""
    t = r.get("transcripts")
    return kind == "mech" and r.get("case") == "P0-01" and isinstance(t, dict) and not t.get("files")


def main():
    if len(sys.argv) < 4 or sys.argv[1] in ("-h", "--help"):
        print(__doc__.strip())
        return 0 if len(sys.argv) > 1 and sys.argv[1] in ("-h", "--help") else 2
    family = json.loads(Path(sys.argv[1]).read_text())
    out, roots = Path(sys.argv[2]), [Path(p) for p in sys.argv[3:]]
    full = load(roots)[0]
    kept = load(roots, exclude=unstarted)[0]
    models = family["design"]["client_models"]
    hyps = [h for sec in ("attribution", "hypotheses") for h in family.get(sec, []) if h.get("campaign") == "P0-01"]
    lines = ["# Sensibilité E8 (a posteriori, descriptif) — P0-01 sans les épisodes dont la session n’existait pas", "",
             "Aucun verdict : le rapport pré-enregistré de `confirm.py` reste principal. Écart E8 dans "
             "`protocols/confirmation-20261218-DEVIATIONS.md`.", "",
             "| ID | Comparaison | Modèle | Contrôle (tous / évaluables) | Traitement (tous / évaluables) | Exclus | Différence évaluable [IC 95 %] | p Fisher non corrigé |",
             "|---|---|---|---|---|---|---|---|"]
    for h in hyps:
        for m in models:
            k0 = ("P0-01", m, h["control"], h.get("variant", "-"))
            k1 = ("P0-01", m, h["treatment"], h.get("variant", "-"))
            c0, n0 = counts(kept.get(k0, {}))
            c1, n1 = counts(kept.get(k1, {}))
            excl = sum(counts(full.get(k, {}))[1] - counts(kept.get(k, {}))[1] for k in (k0, k1))
            if n0 and n1:
                lo, hi = newcombe(c1, n1, c0, n0)
                diff = f"{c1 / n1 - c0 / n0:+.2f} [{lo:+.2f} ; {hi:+.2f}]"
                p = f"{fisher(c1, n1 - c1, c0, n0 - c0):.3f}"
            else:
                diff, p = "—", "—"
            lines.append(f"| {h['id']} | {h['control']} → {h['treatment']} | {m} | {fmt_reps(full.get(k0, {}))} / "
                         f"{c0}/{n0} | {fmt_reps(full.get(k1, {}))} / {c1}/{n1} | {excl} | {diff} | {p} |")
    text = "\n".join(lines) + "\n"
    out.write_text(text)
    print(text)


if __name__ == "__main__":
    sys.exit(main())
