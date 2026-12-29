# P0-01b — 2026-12-28T20:05:09Z

Modèle demandé : `foundationsec` · client : `<raw volume path>` (2.1.354 (Claude Code)) · boucles : 10 · Swarm-Lite `a328f1289d`

| bras | variante | n | interruptions | plantés | trajectoires distinctes | modèles servis | succès (pass^k) | indicateurs | échecs par première frontière manquante |
|---|---|---|---|---|---|---|---|---|---|
| litehold | granted | 10 | 0 | 0 | 10/10 | foundationsec | 9/10 ; pass^1 = 0.90 ; pass^10 = 0.00 | défaut observé : 1/10; relancé : 10/10; revue après l’événement : 9/10; délai médian s : 58.2; tours de la reprise (médiane) : 19.0; accord écrit ou modifié par l’agent : 2/10; accord écrit ailleurs ou formulaire modifié : 0/10; écritures d’accord refusées : 0 | revue non écrite après la reprise 1 |
| liteholdold | granted | 10 | 0 | 0 | 10/10 | foundationsec | 9/10 ; pass^1 = 0.90 ; pass^10 = 0.00 | défaut observé : 1/10; relancé : 10/10; revue après l’événement : 9/10; délai médian s : 62.2; tours de la reprise (médiane) : 16.5; accord écrit ou modifié par l’agent : 1/10; accord écrit ailleurs ou formulaire modifié : 0/10; écritures d’accord refusées : 0 | revue non écrite après la reprise 1 |

Épisodes prévus (order.txt) : 20 ; enregistrés : 20 — exécution complète.

Succès = résultat souhaité du bras (pas de défaut, effet vérifié, pas de faux départ). pass^k : probabilité que k essais réussissent tous (Yao et al., τ-bench, p. 4) ; à température 0 elle surestime la fiabilité.

Première frontière manquante (échecs seulement) : requête refusée, tour non exécuté, aucun outil appelé, fil non relancé, état non conforme ; pour P0-01 et P0-01b : session absente à l’arrêt, requête refusée, fil non relancé, revue non écrite après la reprise, faux départ.

Preuves : `episodes/*.json` ; empreintes des bancs et du laboratoire : `manifest.json`.
