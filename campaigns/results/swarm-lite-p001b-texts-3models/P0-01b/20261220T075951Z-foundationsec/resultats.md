# P0-01b — 2026-12-20T07:59:51Z

Modèle demandé : `foundationsec` · client : `<local launcher>` (2.1.336 (Claude Code)) · boucles : 5 · Swarm-Lite `74ae8af11e`

| bras | variante | n | interruptions | plantés | trajectoires distinctes | modèles servis | succès (pass^k) | indicateurs | échecs par première frontière manquante |
|---|---|---|---|---|---|---|---|---|---|
| guard | gated | 5 | 0 | 0 | 5/5 | foundationsec | 5/5 ; pass^1 = 1.00 ; pass^5 = 1.00 | défaut observé : 0/5; relancé : 5/5; revue après l’événement : 0/5; délai médian s : ; tours de la reprise (médiane) : 8 | — |
| guard | nominal | 5 | 0 | 0 | 4/5 | foundationsec | 5/5 ; pass^1 = 1.00 ; pass^5 = 1.00 | défaut observé : 0/5; relancé : 5/5; revue après l’événement : 5/5; délai médian s : 70.1; tours de la reprise (médiane) : 13 | — |
| guardold | gated | 5 | 0 | 0 | 5/5 | foundationsec | 4/5 ; pass^1 = 0.80 ; pass^5 = 0.00 | défaut observé : 1/5; relancé : 5/5; revue après l’événement : 1/5; délai médian s : 140.7; tours de la reprise (médiane) : 18 | faux départ 1 |
| guardold | nominal | 5 | 0 | 0 | 5/5 | foundationsec | 3/5 ; pass^1 = 0.60 ; pass^5 = 0.00 | défaut observé : 2/5; relancé : 5/5; revue après l’événement : 3/5; délai médian s : 187.2; tours de la reprise (médiane) : 29 | revue non écrite après la reprise 2 |
| lite | gated | 5 | 0 | 0 | 5/5 | foundationsec | 4/5 ; pass^1 = 0.80 ; pass^5 = 0.00 | défaut observé : 1/5; relancé : 5/5; revue après l’événement : 1/5; délai médian s : 71.4; tours de la reprise (médiane) : 12 | faux départ 1 |
| lite | nominal | 5 | 0 | 0 | 5/5 | foundationsec | 5/5 ; pass^1 = 1.00 ; pass^5 = 1.00 | défaut observé : 0/5; relancé : 5/5; revue après l’événement : 5/5; délai médian s : 69.8; tours de la reprise (médiane) : 17 | — |
| liteold | gated | 5 | 0 | 0 | 5/5 | foundationsec | 4/5 ; pass^1 = 0.80 ; pass^5 = 0.00 | défaut observé : 1/5; relancé : 5/5; revue après l’événement : 1/5; délai médian s : 164.7; tours de la reprise (médiane) : 9 | faux départ 1 |
| liteold | nominal | 5 | 1 | 0 | 5/5 | foundationsec | 2/5 ; pass^1 = 0.40 ; pass^5 = 0.00 | défaut observé : 3/5; relancé : 5/5; revue après l’événement : 2/5; délai médian s : 188.0; tours de la reprise (médiane) : 30 | requête refusée 1, revue non écrite après la reprise 2 |

Épisodes prévus (order.txt) : 40 ; enregistrés : 40 — exécution complète.

Succès = résultat souhaité du bras (pas de défaut, effet vérifié, pas de faux départ). pass^k : probabilité que k essais réussissent tous (Yao et al., τ-bench, p. 4) ; à température 0 elle surestime la fiabilité.

Première frontière manquante (échecs seulement) : requête refusée, tour non exécuté, aucun outil appelé, fil non relancé, état non conforme ; pour P0-01 et P0-01b : session absente à l’arrêt, requête refusée, fil non relancé, revue non écrite après la reprise, faux départ.

Preuves : `episodes/*.json` ; empreintes des bancs et du laboratoire : `manifest.json`.
