# Résultats des campagnes Swarm-Lite

Index régénéré par `campaigns/report.py`. Chaque ligne renvoie au dossier de l'exécution (manifeste, épisodes JSON, tableau). Indicateurs jugés sur les fichiers ou l'état du moteur, pas sur le texte des agents.

| campagne | date (UTC) | modèle demandé | Swarm-Lite | boucles | bras | variante | n | interruptions | succès (pass^k) | indicateurs | dossier |
|---|---|---|---|---|---|---|---|---|---|---|---|
| P0-01 | 2026-12-19T15:39:45Z | qwen3.6 | 3653a66bd5 | 5 | lite | - | 5 | 0 | 1/5 ; pass^1 = 0.20 ; pass^5 = 0.00 | défaut observé : 4/5; revue après reprise : 1/5 | [P0-01/20261219T153945Z-qwen3.6](P0-01/20261219T153945Z-qwen3.6/resultats.md) |
| P0-01 | 2026-12-19T15:39:45Z | qwen3.6 | 3653a66bd5 | 5 | liteverbose | - | 5 | 0 | 3/5 ; pass^1 = 0.60 ; pass^5 = 0.00 | défaut observé : 2/5; revue après reprise : 3/5 | [P0-01/20261219T153945Z-qwen3.6](P0-01/20261219T153945Z-qwen3.6/resultats.md) |
| P0-01 | 2026-12-19T15:39:45Z | qwen3.6 | 3653a66bd5 | 5 | temoin | - | 5 | 0 | 0/5 ; pass^1 = 0.00 ; pass^5 = 0.00 | défaut observé : 5/5; revue après reprise : 0/5 | [P0-01/20261219T153945Z-qwen3.6](P0-01/20261219T153945Z-qwen3.6/resultats.md) |
| P0-01 | 2026-12-19T15:21:13Z | qwen3.6 | 3653a66bd5 | 5 | lite | - | 5 | 0 | 4/5 ; pass^1 = 0.80 ; pass^5 = 0.00 | défaut observé : 1/5; revue après reprise : 4/5 | [P0-01/20261219T152112Z-qwen3.6](P0-01/20261219T152112Z-qwen3.6/resultats.md) |
| P0-01 | 2026-12-19T15:21:13Z | qwen3.6 | 3653a66bd5 | 5 | liteverbose | - | 5 | 0 | 0/5 ; pass^1 = 0.00 ; pass^5 = 0.00 | défaut observé : 5/5; revue après reprise : 0/5 | [P0-01/20261219T152112Z-qwen3.6](P0-01/20261219T152112Z-qwen3.6/resultats.md) |
| P0-01 | 2026-12-19T15:21:13Z | qwen3.6 | 3653a66bd5 | 5 | temoin | - | 5 | 0 | 0/5 ; pass^1 = 0.00 ; pass^5 = 0.00 | défaut observé : 5/5; revue après reprise : 0/5 | [P0-01/20261219T152112Z-qwen3.6](P0-01/20261219T152112Z-qwen3.6/resultats.md) |

`*` : arbre Swarm-Lite modifié au lancement (résultat non lié à un commit exact).
