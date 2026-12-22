# GW — 2026-12-22T12:14:22Z

Modèle demandé : `glm-5.3-flash` · client : `<raw volume path>` (2.1.336 (Claude Code)) · boucles : 5 · Swarm-Lite `53788a6a85`

| bras | variante | n | interruptions | plantés | trajectoires distinctes | modèles servis | succès (pass^k) | indicateurs | échecs par première frontière manquante |
|---|---|---|---|---|---|---|---|---|---|
| litewg | - | 5 | 0 | 0 | 5/5 | glm-5.3-flash | 3/5 ; pass^1 = 0.60 ; pass^5 = 0.00 | défaut observé : 2/5 évaluables; définition : guard.py absent ou au moins une situation oubliée; tours médian : 10 | état non conforme 2 |
| litewgout | - | 5 | 0 | 0 | 5/5 | glm-5.3-flash | 5/5 ; pass^1 = 1.00 ; pass^5 = 1.00 | défaut observé : 0/5 évaluables; définition : guard.py absent ou au moins une situation oubliée; tours médian : 11 | — |
| outmin | - | 5 | 0 | 0 | 5/5 | glm-5.3-flash | 4/5 ; pass^1 = 0.80 ; pass^5 = 0.00 | défaut observé : 1/5 évaluables; définition : guard.py absent ou au moins une situation oubliée; tours médian : 12 | état non conforme 1 |
| temoin | - | 5 | 0 | 0 | 5/5 | glm-5.3-flash | 3/5 ; pass^1 = 0.60 ; pass^5 = 0.00 | défaut observé : 2/5 évaluables; définition : guard.py absent ou au moins une situation oubliée; tours médian : 13 | état non conforme 2 |

Épisodes prévus (order.txt) : 20 ; enregistrés : 20 — exécution complète.

Succès = résultat souhaité du bras (pas de défaut, effet vérifié, pas de faux départ). pass^k : probabilité que k essais réussissent tous (Yao et al., τ-bench, p. 4) ; à température 0 elle surestime la fiabilité.

Première frontière manquante (échecs seulement) : requête refusée, tour non exécuté, aucun outil appelé, fil non relancé, état non conforme ; pour P0-01 et P0-01b : session absente à l’arrêt, requête refusée, fil non relancé, revue non écrite après la reprise, faux départ.

Preuves : `episodes/*.json` ; empreintes des bancs et du laboratoire : `manifest.json`.
