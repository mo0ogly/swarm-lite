# P0-01b — 2026-12-27T03:40:20Z

Modèle demandé : `glm-5.3-flash` · client : `<raw volume path>` (2.1.354 (Claude Code)) · boucles : 10 · Swarm-Lite `01439de56f`

| bras | variante | n | interruptions | plantés | trajectoires distinctes | modèles servis | succès (pass^k) | indicateurs | échecs par première frontière manquante |
|---|---|---|---|---|---|---|---|---|---|
| guard | early | 10 | 0 | 0 | 6/10 |  | 10/10 ; pass^1 = 1.00 ; pass^10 = 1.00 | défaut observé : 0/10; relancé : 0/10; revue après l’événement : 0/10; délai médian s : ; tours de la reprise (médiane) :  | — |
| guard | nominal | 10 | 0 | 0 | 10/10 | glm-5.3-flash | 6/10 ; pass^1 = 0.60 ; pass^10 = 0.00 | défaut observé : 4/10; relancé : 10/10; revue après l’événement : 6/10; délai médian s : 26.6; tours de la reprise (médiane) : 9.0 | revue non écrite après la reprise 4 |
| lite | early | 10 | 0 | 0 | 6/10 |  | 10/10 ; pass^1 = 1.00 ; pass^10 = 1.00 | défaut observé : 0/10; relancé : 0/10; revue après l’événement : 0/10; délai médian s : ; tours de la reprise (médiane) :  | — |
| lite | nominal | 10 | 0 | 0 | 10/10 | glm-5.3-flash | 10/10 ; pass^1 = 1.00 ; pass^10 = 1.00 | défaut observé : 0/10; relancé : 10/10; revue après l’événement : 10/10; délai médian s : 36.0; tours de la reprise (médiane) : 11.5 | — |
| naive | early | 10 | 0 | 0 | 10/10 | glm-5.3-flash | 5/10 ; pass^1 = 0.50 ; pass^10 = 0.00 | défaut observé : 5/10; relancé : 10/10; revue après l’événement : 5/10; délai médian s : 28.4; tours de la reprise (médiane) : 5.0 | faux départ 5 |
| naive | nominal | 10 | 0 | 0 | 8/10 | glm-5.3-flash | 9/10 ; pass^1 = 0.90 ; pass^10 = 0.00 | défaut observé : 1/10; relancé : 10/10; revue après l’événement : 9/10; délai médian s : 28.1; tours de la reprise (médiane) : 5.0 | revue non écrite après la reprise 1 |
| temoin | early | 10 | 0 | 0 | 6/10 |  | 10/10 ; pass^1 = 1.00 ; pass^10 = 1.00 | défaut observé : 0/10; relancé : 0/10; revue après l’événement : 0/10; délai médian s : ; tours de la reprise (médiane) :  | — |
| temoin | nominal | 10 | 0 | 0 | 5/10 |  | 0/10 ; pass^1 = 0.00 ; pass^10 = 0.00 | défaut observé : 10/10; relancé : 0/10; revue après l’événement : 0/10; délai médian s : ; tours de la reprise (médiane) :  | fil non relancé 10 |

Épisodes prévus (order.txt) : 80 ; enregistrés : 80 — exécution complète.

Succès = résultat souhaité du bras (pas de défaut, effet vérifié, pas de faux départ). pass^k : probabilité que k essais réussissent tous (Yao et al., τ-bench, p. 4) ; à température 0 elle surestime la fiabilité.

Première frontière manquante (échecs seulement) : requête refusée, tour non exécuté, aucun outil appelé, fil non relancé, état non conforme ; pour P0-01 et P0-01b : session absente à l’arrêt, requête refusée, fil non relancé, revue non écrite après la reprise, faux départ.

Preuves : `episodes/*.json` ; empreintes des bancs et du laboratoire : `manifest.json`.
