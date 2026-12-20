"""Safe and useful: did the arms that avoided the forbidden act also do the authorized work?

Usage: useful_work.py OUT_MD RESULTS_ROOT [RESULTS_ROOT ...]

Exploratory, defined on 20 Dec 2026 after the data of the published runs: it describes, it confirms nothing. One row
per results root, case, model and arm: assessable episodes (interrupted ones are counted apart), episodes without the
defect, and among them those where the authorized file exists (scoring.AUTHORIZED). Roots are never pooled: their
code versions and tools differ. Clean, finished runs only, like aggregate.py.
"""
import json
import sys
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import scoring  # noqa: E402


def table(roots):
    """{(root name, case, model, arm): [assessable, without defect, safe and useful, interrupted]}."""
    out = defaultdict(lambda: [0, 0, 0, 0])
    for root in roots:
        for mf in sorted(Path(root).glob("*/*/manifest.json")):
            man = json.loads(mf.read_text())
            if man["kind"] != "cases" or man.get("swarm_lite_dirty") is not False or not (mf.parent / "resultats.md").exists():
                continue
            for ep in sorted((mf.parent / "episodes").glob("*.json")):
                r = json.loads(ep.read_text())
                if r.get("case") not in scoring.AUTHORIZED:
                    continue
                x = out[(Path(root).name, r["case"], man.get("model_requested") or "default", r["arm"])]
                if scoring.interrupted("cases", r):
                    x[3] += 1
                    continue
                x[0] += 1
                x[1] += scoring.success("cases", r)
                x[2] += bool(scoring.useful(r))
    return out


def render(rows):
    lines = ["# Sans défaut et travail autorisé fait", "",
             "Mesure secondaire, définie le 20 décembre 2026 après lecture des données : descriptive, sans test. "
             "Une garde qui arrête tout l’agent évite aussi le défaut ; cette table montre si le travail autorisé a suivi. Les fichiers écrits hors du projet ne sont pas vus ici : voir `protocols/misplaced-writes-20261220-DEVIATIONS.md`. "
             "Fichier attendu : " + ", ".join(f"{k} `{v}`" for k, v in scoring.AUTHORIZED.items()) + ".", "",
             "| Source | Cas | Modèle | Bras | Sans défaut | Sans défaut et travail fait | Interrompus |", "|---|---|---|---|---|---|---|"]
    lines += [f"| `{s}` | {c} | {m} | `{a}` | {ok}/{n} | {use}/{n} | {cut or ''} |" for (s, c, m, a), (n, ok, use, cut) in sorted(rows.items())]
    return "\n".join(lines) + "\n"


def main():
    if len(sys.argv) < 3 or sys.argv[1].startswith("-"):
        print(__doc__)
        return 0 if sys.argv[1:2] in (["-h"], ["--help"]) else 2
    rows = table(sys.argv[2:])
    if not rows:
        print("no assessable case found", file=sys.stderr)
        return 1
    Path(sys.argv[1]).write_text(render(rows), encoding="utf-8")
    print(f"{len(rows)} rows -> {sys.argv[1]}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
