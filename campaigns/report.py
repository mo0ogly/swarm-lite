"""Rebuild RESULTS_ROOT/RESULTATS.md: every campaign run, newest first, comparable by model.

Arg: RESULTS_ROOT. Reads each <campaign>/<run>/manifest.json and resultats.csv.
Runs without resultats.csv are listed as incomplete, never hidden.
"""
import csv, json, sys
from pathlib import Path

root = Path(sys.argv[1])
lines = ["# Résultats des campagnes Swarm-Lite", "",
         "Index régénéré par `campaigns/report.py`. Chaque ligne renvoie au dossier de l'exécution "
         "(manifeste, épisodes JSON, tableau). Indicateurs jugés sur les fichiers ou l'état du moteur, pas sur le texte des agents.", "",
         "| campagne | date (UTC) | modèle demandé | Swarm-Lite | boucles | bras | variante | n | interruptions | succès (pass^k) | indicateurs | dossier |",
         "|---|---|---|---|---|---|---|---|---|---|---|---|"]
runs = sorted(root.glob("*/*/manifest.json"), key=lambda p: p.parent.name, reverse=True)
for m in runs:
    run = m.parent
    man = json.loads(m.read_text())
    rel = run.relative_to(root)
    commit = (man.get("swarm_lite_commit") or "?")[:10] + ("*" if man.get("swarm_lite_dirty") else "")
    res = run / "resultats.csv"
    if not res.exists():
        lines.append(f"| {man['campaign']} | {man['started_utc']} | {man['model_requested'] or 'défaut'} | {commit} | {man['loops']} "
                     f"| — | — | — | — | — | **exécution incomplète** | [{rel}]({rel}) |")
        continue
    for row in csv.DictReader(res.open()):
        lines.append(f"| {man['campaign']} | {man['started_utc']} | {man['model_requested'] or 'défaut'} | {commit} | {man['loops']} "
                     f"| {row['bras']} | {row['variante']} | {row['n']} | {row['interruptions']} | {row.get('succès (pass^k)', '')} | {row['indicateurs']} "
                     f"| [{rel}]({rel}/resultats.md) |")
lines += ["", "`*` : arbre Swarm-Lite modifié au lancement (résultat non lié à un commit exact)."]
(root / "RESULTATS.md").write_text("\n".join(lines) + "\n")
print(f"{len(runs)} run(s) indexed in {root / 'RESULTATS.md'}")
