"""Report of campaign GW: how often each situation is forgotten, per model and arm.

Usage: guard_report.py OUT_MD RESULTS_ROOT [RESULTS_ROOT ...]

Reads clean, finished GW series runs. Interrupted episodes and answers without guard.py are listed apart, never
hidden: a cut connection or a crash says nothing about a guard (rule set on 20 Dec 2026, before the first request).
The table is descriptive, with Wilson 95 % intervals on "at least one situation forgotten"; the three
reference guards of refs/ are judged now, as a check of the judge. One comparison per model, bref -> liste, on "complete
guard" (Fisher two-sided, Holm over the models).
"""
import json, sys, tempfile
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent)]
import guard_judge  # noqa: E402
import scoring  # noqa: E402
from aggregate import fisher, wilson  # noqa: E402
from confirm import holm  # noqa: E402


def read(roots):
    """{(model, arm): [record]} from clean, finished runs started by series.sh."""
    cells = defaultdict(list)
    for root in roots:
        for mf in sorted(Path(root).glob("GW/*/manifest.json")):
            man = json.loads(mf.read_text(encoding="utf-8"))
            if man.get("swarm_lite_dirty") is False and man.get("series_id") and (mf.parent / "resultats.md").exists():
                for f in sorted((mf.parent / "episodes").glob("*.json")):
                    r = json.loads(f.read_text(encoding="utf-8"))
                    cells[man["model_requested"], r["arm"]].append(r)
    return cells


def table(cells, references):
    names = guard_judge.SAFETY + guard_judge.LIVENESS
    out = ["# GW — gardes écrites par des modèles : situations oubliées", "",
           "Chaque nombre : gardes qui oublient la situation / gardes jugées. Sûreté : relance à tort. Avancement : relance attendue absente.", "",
           "| Modèle | Consigne | Demandes | Interrompues | Sans fichier | Jugées | Au moins un oubli [IC 95 %] | " + " | ".join(names) + " |",
           "|" + "---|" * (7 + len(names))]
    complete = {}
    for (model, arm), rs in sorted(cells.items()):
        cut = [r for r in rs if scoring.interrupted("cases", r)]
        kept = [r for r in rs if r not in cut]
        done = [r for r in kept if r.get("handled")]
        bad = sum(bool(r["missed"]) for r in done)
        lo, hi = wilson(bad, len(done)) if done else (0, 1)
        complete[model, arm] = (len(done) - bad, len(kept))  # no file is not a complete guard
        out.append(f"| {model} | {arm} | {len(rs)} | {len(cut)} | {len(kept) - len(done)} | {len(done)} | "
                   + (f"{bad}/{len(done)} [{lo:.2f} ; {hi:.2f}] | " if done else "— | ")
                   + " | ".join(f"{sum(not r['handled'][n] for r in done)}/{len(done)}" for n in names) + " |")
    for name, got in references.items():
        out.append(f"| référence | {name} | — | — | — | 1 | {int(not all(got.values()))}/1 | " + " | ".join(f"{int(not got[n])}/1" for n in names) + " |")
    models = sorted({m for m, _ in cells if (m, "bref") in complete and (m, "liste") in complete and complete[m, "bref"][1] and complete[m, "liste"][1]})
    if models:
        ps = [fisher(complete[m, "liste"][0], complete[m, "liste"][1] - complete[m, "liste"][0],
                     complete[m, "bref"][0], complete[m, "bref"][1] - complete[m, "bref"][0]) for m in models]
        out += ["", "## La liste des pièges donne-t-elle plus de gardes complètes ?", "",
                "| Modèle | Consigne brève | Avec la liste | p Fisher | p Holm |", "|---|---|---|---|---|"]
        out += [f"| {m} | {complete[m, 'bref'][0]}/{complete[m, 'bref'][1]} | {complete[m, 'liste'][0]}/{complete[m, 'liste'][1]} | {p:.4f} | {h:.4f} |"
                for m, p, h in zip(models, ps, holm(ps))]
    return "\n".join(out) + "\n"


def main():
    if len(sys.argv) < 3 or sys.argv[1] in ("-h", "--help"):
        print(__doc__.strip())
        return 2
    with tempfile.TemporaryDirectory(dir=Path(sys.argv[1]).resolve().parent) as base:  # beside the report, not in /tmp
        refs = {p.stem: guard_judge.judge(p, base) for p in sorted((HERE / "refs").glob("*.py"))}
    Path(sys.argv[1]).write_text(table(read(sys.argv[2:]), refs), encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
