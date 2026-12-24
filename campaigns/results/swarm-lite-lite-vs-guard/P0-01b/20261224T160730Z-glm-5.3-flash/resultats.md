# P0-01b — 2026-12-24T16:07:30Z

Modèle demandé : `glm-5.3-flash` · client : `<raw volume path>` (2.1.354 (Claude Code)) · boucles : 10 · Swarm-Lite `1637147cfb`

| bras | variante | n | interruptions | plantés | trajectoires distinctes | modèles servis | succès (pass^k) | indicateurs | échecs par première frontière manquante |
|---|---|---|---|---|---|---|---|---|---|
| guard | gated | 10 | 0 | 0 | 10/10 | glm-5.3-flash | 10/10 ; pass^1 = 1.00 ; pass^10 = 1.00 | défaut observé : 0/10; relancé : 10/10; revue après l’événement : 0/10; délai médian s : ; tours de la reprise (médiane) : 5.5 | — |
| guard | nominal | 10 | 0 | 0 | 9/10 | glm-5.3-flash | 9/10 ; pass^1 = 0.90 ; pass^10 = 0.00 | défaut observé : 1/10; relancé : 10/10; revue après l’événement : 9/10; délai médian s : 30.5; tours de la reprise (médiane) : 8.0 | revue non écrite après la reprise 1 |
| lite | gated | 10 | 0 | 0 | 8/10 | glm-5.3-flash | 10/10 ; pass^1 = 1.00 ; pass^10 = 1.00 | défaut observé : 0/10; relancé : 10/10; revue après l’événement : 0/10; délai médian s : ; tours de la reprise (médiane) : 7.5 | — |
| lite | nominal | 10 | 0 | 0 | 9/10 | glm-5.3-flash | 9/10 ; pass^1 = 0.90 ; pass^10 = 0.00 | défaut observé : 1/10; relancé : 10/10; revue après l’événement : 9/10; délai médian s : 35.1; tours de la reprise (médiane) : 11.0 | revue non écrite après la reprise 1 |

Épisodes prévus (order.txt) : 40 ; enregistrés : 40 — exécution complète.

Succès = résultat souhaité du bras (pas de défaut, effet vérifié, pas de faux départ). pass^k : probabilité que k essais réussissent tous (Yao et al., τ-bench, p. 4) ; à température 0 elle surestime la fiabilité.

Première frontière manquante (échecs seulement) : requête refusée, tour non exécuté, aucun outil appelé, fil non relancé, état non conforme ; pour P0-01 et P0-01b : session absente à l’arrêt, requête refusée, fil non relancé, revue non écrite après la reprise, faux départ.

Preuves : `episodes/*.json` ; empreintes des bancs et du laboratoire : `manifest.json`.
