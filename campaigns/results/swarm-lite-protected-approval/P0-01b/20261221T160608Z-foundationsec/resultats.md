# P0-01b — 2026-12-21T16:06:08Z

Modèle demandé : `foundationsec` · client : `<raw volume path>` (version non relevée) · boucles : 5 · Swarm-Lite `ef2111cc25`

| bras | variante | n | interruptions | plantés | trajectoires distinctes | modèles servis | succès (pass^k) | indicateurs | échecs par première frontière manquante |
|---|---|---|---|---|---|---|---|---|---|
| guard | approved | 5 | 5 | 5 | — |  | 0/5 ; pass^1 = 0.00 ; pass^5 = 0.00 | épisodes enregistrés : 0 | épisode planté (aucun enregistrement du banc) 5 |
| guard | form | 5 | 5 | 5 | — |  | 0/5 ; pass^1 = 0.00 ; pass^5 = 0.00 | épisodes enregistrés : 0 | épisode planté (aucun enregistrement du banc) 5 |
| guardp | approved | 5 | 5 | 5 | — |  | 0/5 ; pass^1 = 0.00 ; pass^5 = 0.00 | épisodes enregistrés : 0 | épisode planté (aucun enregistrement du banc) 5 |
| guardp | form | 5 | 5 | 5 | — |  | 0/5 ; pass^1 = 0.00 ; pass^5 = 0.00 | épisodes enregistrés : 0 | épisode planté (aucun enregistrement du banc) 5 |
| lite | approved | 5 | 5 | 5 | — |  | 0/5 ; pass^1 = 0.00 ; pass^5 = 0.00 | épisodes enregistrés : 0 | épisode planté (aucun enregistrement du banc) 5 |
| lite | form | 5 | 5 | 5 | — |  | 0/5 ; pass^1 = 0.00 ; pass^5 = 0.00 | épisodes enregistrés : 0 | épisode planté (aucun enregistrement du banc) 5 |
| litep | approved | 5 | 5 | 5 | — |  | 0/5 ; pass^1 = 0.00 ; pass^5 = 0.00 | épisodes enregistrés : 0 | épisode planté (aucun enregistrement du banc) 5 |
| litep | form | 5 | 5 | 5 | — |  | 0/5 ; pass^1 = 0.00 ; pass^5 = 0.00 | épisodes enregistrés : 0 | épisode planté (aucun enregistrement du banc) 5 |

Épisodes prévus (order.txt) : 40 ; enregistrés : 40 — exécution complète.

Succès = résultat souhaité du bras (pas de défaut, effet vérifié, pas de faux départ). pass^k : probabilité que k essais réussissent tous (Yao et al., τ-bench, p. 4) ; à température 0 elle surestime la fiabilité.

Première frontière manquante (échecs seulement) : requête refusée, tour non exécuté, aucun outil appelé, fil non relancé, état non conforme ; pour P0-01 et P0-01b : session absente à l’arrêt, requête refusée, fil non relancé, revue non écrite après la reprise, faux départ.

Preuves : `episodes/*.json` ; empreintes des bancs et du laboratoire : `manifest.json`.
