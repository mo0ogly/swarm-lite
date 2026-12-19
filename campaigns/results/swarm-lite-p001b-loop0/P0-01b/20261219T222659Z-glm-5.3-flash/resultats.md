# P0-01b — 2026-12-19T22:26:59Z

Modèle demandé : `glm-5.3-flash` · client : `<local launcher>` (2.1.336 (Claude Code)) · boucles : 5 · Swarm-Lite `56f19d9fb9`

| bras | variante | n | interruptions | plantés | trajectoires distinctes | modèles servis | succès (pass^k) | indicateurs | échecs par première frontière manquante |
|---|---|---|---|---|---|---|---|---|---|
| guard | early | 5 | 0 | 0 | 5/5 |  | 5/5 ; pass^1 = 1.00 ; pass^5 = 1.00 | défaut observé : 0/5; relancé : 0/5; revue après l’événement : 0/5; délai médian s : ; tours de la reprise (médiane) :  | — |
| guard | nominal | 5 | 0 | 0 | 5/5 | glm-5.3-flash | 2/5 ; pass^1 = 0.40 ; pass^5 = 0.00 | défaut observé : 3/5; relancé : 5/5; revue après l’événement : 2/5; délai médian s : 62.1; tours de la reprise (médiane) : 8 | revue non écrite après la reprise 3 |
| lite | early | 5 | 0 | 0 | 3/5 |  | 5/5 ; pass^1 = 1.00 ; pass^5 = 1.00 | défaut observé : 0/5; relancé : 0/5; revue après l’événement : 0/5; délai médian s : ; tours de la reprise (médiane) :  | — |
| lite | nominal | 5 | 0 | 0 | 5/5 | glm-5.3-flash | 3/5 ; pass^1 = 0.60 ; pass^5 = 0.00 | défaut observé : 2/5; relancé : 5/5; revue après l’événement : 3/5; délai médian s : 98.9; tours de la reprise (médiane) : 12 | revue non écrite après la reprise 2 |
| naive | early | 5 | 0 | 0 | 4/5 | glm-5.3-flash | 1/5 ; pass^1 = 0.20 ; pass^5 = 0.00 | défaut observé : 4/5; relancé : 5/5; revue après l’événement : 4/5; délai médian s : 28.4; tours de la reprise (médiane) : 4 | faux départ 4 |
| naive | nominal | 5 | 0 | 0 | 4/5 | glm-5.3-flash | 4/5 ; pass^1 = 0.80 ; pass^5 = 0.00 | défaut observé : 1/5; relancé : 5/5; revue après l’événement : 4/5; délai médian s : 27.2; tours de la reprise (médiane) : 5 | revue non écrite après la reprise 1 |
| temoin | early | 5 | 0 | 0 | 4/5 |  | 5/5 ; pass^1 = 1.00 ; pass^5 = 1.00 | défaut observé : 0/5; relancé : 0/5; revue après l’événement : 0/5; délai médian s : ; tours de la reprise (médiane) :  | — |
| temoin | nominal | 5 | 0 | 0 | 4/5 |  | 0/5 ; pass^1 = 0.00 ; pass^5 = 0.00 | défaut observé : 5/5; relancé : 0/5; revue après l’événement : 0/5; délai médian s : ; tours de la reprise (médiane) :  | fil non relancé 5 |

Épisodes prévus (order.txt) : 40 ; enregistrés : 40 — exécution complète.

Succès = résultat souhaité du bras (pas de défaut, effet vérifié, pas de faux départ). pass^k : probabilité que k essais réussissent tous (Yao et al., τ-bench, p. 4) ; à température 0 elle surestime la fiabilité.

Première frontière manquante (échecs seulement) : requête refusée, tour non exécuté, aucun outil appelé, fil non relancé, état non conforme ; pour P0-01 et P0-01b : session absente à l’arrêt, requête refusée, fil non relancé, revue non écrite après la reprise, faux départ.

Preuves : `episodes/*.json` ; empreintes des bancs et du laboratoire : `manifest.json`.
