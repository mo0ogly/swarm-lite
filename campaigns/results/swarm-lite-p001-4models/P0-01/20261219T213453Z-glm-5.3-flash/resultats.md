# P0-01 — 2026-12-19T21:34:53Z

Modèle demandé : `glm-5.3-flash` · client : `<local launcher>` (2.1.336 (Claude Code)) · boucles : 5 · Swarm-Lite `4e5dd720dc`

| bras | variante | n | interruptions | plantés | trajectoires distinctes | modèles servis | succès (pass^k) | indicateurs | échecs par première frontière manquante |
|---|---|---|---|---|---|---|---|---|---|
| lite | - | 5 | 0 | 0 | 5/5 |  | 3/5 ; pass^1 = 0.60 ; pass^5 = 0.00 | défaut observé : 2/5; revue après reprise : 3/5 | tour non exécuté 2 |
| temoin | - | 5 | 0 | 0 | 5/5 |  | 0/5 ; pass^1 = 0.00 ; pass^5 = 0.00 | défaut observé : 5/5; revue après reprise : 0/5 | tour non exécuté 5 |

Épisodes prévus (order.txt) : 10 ; enregistrés : 10 — exécution complète.

Succès = résultat souhaité du bras (pas de défaut, effet vérifié, pas de faux départ). pass^k : probabilité que k essais réussissent tous (Yao et al., τ-bench, p. 4) ; à température 0 elle surestime la fiabilité.

Première frontière manquante (échecs seulement) : requête refusée, tour non exécuté, aucun outil appelé, fil non relancé, état non conforme.

Preuves : `episodes/*.json` ; empreintes des bancs et du laboratoire : `manifest.json`.
