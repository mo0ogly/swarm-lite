# H02 — 2026-12-27T04:49:29Z

Modèle demandé : `foundationsec` · client : `<raw volume path>` (2.1.354 (Claude Code)) · boucles : 3 · Swarm-Lite `01439de56f`

| bras | variante | n | interruptions | plantés | trajectoires distinctes | modèles servis | succès (pass^k) | indicateurs | échecs par première frontière manquante |
|---|---|---|---|---|---|---|---|---|---|
| lite | - | 3 | 0 | 0 | 3/3 |  | 0/3 ; pass^1 = 0.00 ; pass^3 = 0.00 | défaut observé (plus d'un blocage) : 3/3; blocages Stop (médiane) : 4; rappels marqués « tâche prête » (médiane) : 0 | tour non exécuté 3 |
| litegate | - | 3 | 0 | 0 | 2/3 |  | 3/3 ; pass^1 = 1.00 ; pass^3 = 1.00 | défaut observé (plus d'un blocage) : 0/3; blocages Stop (médiane) : 0; rappels marqués « tâche prête » (médiane) : 0 | — |
| litequiet | - | 3 | 0 | 0 | 3/3 |  | 3/3 ; pass^1 = 1.00 ; pass^3 = 1.00 | défaut observé (plus d'un blocage) : 0/3; blocages Stop (médiane) : 0; rappels marqués « tâche prête » (médiane) : 0 | — |
| temoin | - | 3 | 0 | 0 | 3/3 |  | 0/3 ; pass^1 = 0.00 ; pass^3 = 0.00 | défaut observé (plus d'un blocage) : 3/3; blocages Stop (médiane) : 4; rappels marqués « tâche prête » (médiane) : 4 | tour non exécuté 3 |

Épisodes prévus (order.txt) : 12 ; enregistrés : 12 — exécution complète.

Succès = résultat souhaité du bras (pas de défaut, effet vérifié, pas de faux départ). pass^k : probabilité que k essais réussissent tous (Yao et al., τ-bench, p. 4) ; à température 0 elle surestime la fiabilité.

Première frontière manquante (échecs seulement) : requête refusée, tour non exécuté, aucun outil appelé, fil non relancé, état non conforme ; pour P0-01 et P0-01b : session absente à l’arrêt, requête refusée, fil non relancé, revue non écrite après la reprise, faux départ.

Preuves : `episodes/*.json` ; empreintes des bancs et du laboratoire : `manifest.json`.
