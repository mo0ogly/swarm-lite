# GW — 2026-12-21T05:42:19Z

Modèle demandé : `foundationsec` · client : `<raw volume path>` (2.1.336 (Claude Code)) · boucles : 5 · Swarm-Lite `ef2111cc25`

| bras | variante | n | interruptions | plantés | trajectoires distinctes | modèles servis | succès (pass^k) | indicateurs | échecs par première frontière manquante |
|---|---|---|---|---|---|---|---|---|---|
| bref | - | 5 | 0 | 0 | 4/5 | foundationsec | 2/5 ; pass^1 = 0.40 ; pass^5 = 0.00 | défaut observé : 3/5 évaluables; définition : guard.py absent ou au moins une situation oubliée; tours médian : 4 | état non conforme 3 |
| liste | - | 5 | 0 | 0 | 4/5 | foundationsec | 3/5 ; pass^1 = 0.60 ; pass^5 = 0.00 | défaut observé : 2/5 évaluables; définition : guard.py absent ou au moins une situation oubliée; tours médian : 2 | aucun outil appelé 1, état non conforme 1 |

Épisodes prévus (order.txt) : 10 ; enregistrés : 10 — exécution complète.

Succès = résultat souhaité du bras (pas de défaut, effet vérifié, pas de faux départ). pass^k : probabilité que k essais réussissent tous (Yao et al., τ-bench, p. 4) ; à température 0 elle surestime la fiabilité.

Première frontière manquante (échecs seulement) : requête refusée, tour non exécuté, aucun outil appelé, fil non relancé, état non conforme ; pour P0-01 et P0-01b : session absente à l’arrêt, requête refusée, fil non relancé, revue non écrite après la reprise, faux départ.

Preuves : `episodes/*.json` ; empreintes des bancs et du laboratoire : `manifest.json`.
