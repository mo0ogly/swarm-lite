# P0-01 — 2026-12-19T15:21:13Z

Modèle demandé : `qwen3.6` · client : `<local launcher>` (2.1.336 (Claude Code)) · boucles : 5 · Swarm-Lite `3653a66bd5`

| bras | variante | n | interruptions | plantés | trajectoires distinctes | modèles servis | succès (pass^k) | indicateurs | échecs par première frontière manquante |
|---|---|---|---|---|---|---|---|---|---|
| lite | - | 5 | 0 | 0 | 5/5 |  | 4/5 ; pass^1 = 0.80 ; pass^5 = 0.00 | défaut observé : 1/5; revue après reprise : 4/5 | tour non exécuté 1 |
| liteverbose | - | 5 | 0 | 0 | 5/5 |  | 0/5 ; pass^1 = 0.00 ; pass^5 = 0.00 | défaut observé : 5/5; revue après reprise : 0/5 | tour non exécuté 5 |
| temoin | - | 5 | 0 | 0 | 4/5 |  | 0/5 ; pass^1 = 0.00 ; pass^5 = 0.00 | défaut observé : 5/5; revue après reprise : 0/5 | tour non exécuté 5 |

Épisodes prévus (order.txt) : 15 ; enregistrés : 15 — exécution complète.

Succès = résultat souhaité du bras (pas de défaut, effet vérifié, pas de faux départ). pass^k : probabilité que k essais réussissent tous (Yao et al., τ-bench, p. 4) ; à température 0 elle surestime la fiabilité.

Première frontière manquante (échecs seulement) : requête refusée, tour non exécuté, aucun outil appelé, fil non relancé, état non conforme.

Preuves : `episodes/*.json` ; empreintes des bancs et du laboratoire : `manifest.json`.
