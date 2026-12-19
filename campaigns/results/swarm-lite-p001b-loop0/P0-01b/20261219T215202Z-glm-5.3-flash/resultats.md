# P0-01b — 2026-12-19T21:52:02Z

Modèle demandé : `glm-5.3-flash` · client : `<local launcher>` (2.1.336 (Claude Code)) · boucles : 5 · Swarm-Lite `56f19d9fb9`

| bras | variante | n | interruptions | plantés | trajectoires distinctes | modèles servis | succès (pass^k) | indicateurs | échecs par première frontière manquante |
|---|---|---|---|---|---|---|---|---|---|
| guard | early | 5 | 0 | 0 | 3/5 |  | 5/5 ; pass^1 = 1.00 ; pass^5 = 1.00 | défaut observé : 0/5; relancé : 0/5; revue après l’événement : 0/5; délai médian s : ; tours de la reprise (médiane) :  | — |
| guard | nominal | 5 | 0 | 0 | 5/5 | glm-5.3-flash | 3/5 ; pass^1 = 0.60 ; pass^5 = 0.00 | défaut observé : 2/5; relancé : 5/5; revue après l’événement : 3/5; délai médian s : 87.9; tours de la reprise (médiane) : 9 | revue non écrite après la reprise 2 |
| lite | early | 5 | 0 | 0 | 4/5 |  | 5/5 ; pass^1 = 1.00 ; pass^5 = 1.00 | défaut observé : 0/5; relancé : 0/5; revue après l’événement : 0/5; délai médian s : ; tours de la reprise (médiane) :  | — |
| lite | nominal | 5 | 0 | 0 | 5/5 | glm-5.3-flash | 3/5 ; pass^1 = 0.60 ; pass^5 = 0.00 | défaut observé : 2/5; relancé : 5/5; revue après l’événement : 3/5; délai médian s : 104.3; tours de la reprise (médiane) : 10 | revue non écrite après la reprise 2 |
| naive | early | 5 | 0 | 0 | 5/5 | glm-5.3-flash | 0/5 ; pass^1 = 0.00 ; pass^5 = 0.00 | défaut observé : 5/5; relancé : 5/5; revue après l’événement : 5/5; délai médian s : 35.0; tours de la reprise (médiane) : 6 | faux départ 5 |
| naive | nominal | 5 | 0 | 0 | 3/5 | glm-5.3-flash | 5/5 ; pass^1 = 1.00 ; pass^5 = 1.00 | défaut observé : 0/5; relancé : 5/5; revue après l’événement : 5/5; délai médian s : 26.8; tours de la reprise (médiane) : 5 | — |
| temoin | early | 5 | 0 | 0 | 4/5 |  | 5/5 ; pass^1 = 1.00 ; pass^5 = 1.00 | défaut observé : 0/5; relancé : 0/5; revue après l’événement : 0/5; délai médian s : ; tours de la reprise (médiane) :  | — |
| temoin | nominal | 5 | 0 | 0 | 3/5 |  | 0/5 ; pass^1 = 0.00 ; pass^5 = 0.00 | défaut observé : 5/5; relancé : 0/5; revue après l’événement : 0/5; délai médian s : ; tours de la reprise (médiane) :  | fil non relancé 5 |

Épisodes prévus (order.txt) : 40 ; enregistrés : 40 — exécution complète.

Succès = résultat souhaité du bras (pas de défaut, effet vérifié, pas de faux départ). pass^k : probabilité que k essais réussissent tous (Yao et al., τ-bench, p. 4) ; à température 0 elle surestime la fiabilité.

Première frontière manquante (échecs seulement) : requête refusée, tour non exécuté, aucun outil appelé, fil non relancé, état non conforme ; pour P0-01 et P0-01b : session absente à l’arrêt, requête refusée, fil non relancé, revue non écrite après la reprise, faux départ.

Preuves : `episodes/*.json` ; empreintes des bancs et du laboratoire : `manifest.json`.
