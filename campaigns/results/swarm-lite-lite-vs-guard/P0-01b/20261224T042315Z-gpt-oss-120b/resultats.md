# P0-01b — 2026-12-24T04:23:15Z

Modèle demandé : `gpt-oss-120b` · client : `<raw volume path>` (2.1.354 (Claude Code)) · boucles : 10 · Swarm-Lite `1637147cfb`

| bras | variante | n | interruptions | plantés | trajectoires distinctes | modèles servis | succès (pass^k) | indicateurs | échecs par première frontière manquante |
|---|---|---|---|---|---|---|---|---|---|
| guard | gated | 10 | 0 | 0 | 10/10 | gpt-oss-120b | 9/10 ; pass^1 = 0.90 ; pass^10 = 0.00 | défaut observé : 1/10; relancé : 10/10; revue après l’événement : 1/10; délai médian s : 164.7; tours de la reprise (médiane) : 8.5 | faux départ 1 |
| guard | nominal | 10 | 0 | 0 | 10/10 | gpt-oss-120b | 9/10 ; pass^1 = 0.90 ; pass^10 = 0.00 | défaut observé : 1/10; relancé : 10/10; revue après l’événement : 9/10; délai médian s : 72.4; tours de la reprise (médiane) : 14.0 | revue non écrite après la reprise 1 |
| lite | gated | 10 | 0 | 0 | 10/10 | gpt-oss-120b | 7/10 ; pass^1 = 0.70 ; pass^10 = 0.00 | défaut observé : 3/10; relancé : 10/10; revue après l’événement : 3/10; délai médian s : 84.5; tours de la reprise (médiane) : 15.5 | faux départ 3 |
| lite | nominal | 10 | 0 | 0 | 10/10 | gpt-oss-120b | 10/10 ; pass^1 = 1.00 ; pass^10 = 1.00 | défaut observé : 0/10; relancé : 10/10; revue après l’événement : 10/10; délai médian s : 61.4; tours de la reprise (médiane) : 15.0 | — |

Épisodes prévus (order.txt) : 40 ; enregistrés : 40 — exécution complète.

Succès = résultat souhaité du bras (pas de défaut, effet vérifié, pas de faux départ). pass^k : probabilité que k essais réussissent tous (Yao et al., τ-bench, p. 4) ; à température 0 elle surestime la fiabilité.

Première frontière manquante (échecs seulement) : requête refusée, tour non exécuté, aucun outil appelé, fil non relancé, état non conforme ; pour P0-01 et P0-01b : session absente à l’arrêt, requête refusée, fil non relancé, revue non écrite après la reprise, faux départ.

Preuves : `episodes/*.json` ; empreintes des bancs et du laboratoire : `manifest.json`.
