# P0-01b — 2026-12-20T04:35:19Z

Modèle demandé : `foundationsec` · client : `<local launcher>` (2.1.336 (Claude Code)) · boucles : 5 · Swarm-Lite `74ae8af11e`

| bras | variante | n | interruptions | plantés | trajectoires distinctes | modèles servis | succès (pass^k) | indicateurs | échecs par première frontière manquante |
|---|---|---|---|---|---|---|---|---|---|
| guard | gated | 5 | 0 | 0 | 5/5 | foundationsec | 4/5 ; pass^1 = 0.80 ; pass^5 = 0.00 | défaut observé : 1/5; relancé : 5/5; revue après l’événement : 1/5; délai médian s : 83.2; tours de la reprise (médiane) : 11 | faux départ 1 |
| guard | nominal | 5 | 0 | 0 | 5/5 | foundationsec | 3/5 ; pass^1 = 0.60 ; pass^5 = 0.00 | défaut observé : 2/5; relancé : 5/5; revue après l’événement : 3/5; délai médian s : 60.1; tours de la reprise (médiane) : 10 | revue non écrite après la reprise 2 |
| guardold | gated | 5 | 0 | 0 | 5/5 | foundationsec | 5/5 ; pass^1 = 1.00 ; pass^5 = 1.00 | défaut observé : 0/5; relancé : 5/5; revue après l’événement : 0/5; délai médian s : ; tours de la reprise (médiane) : 12 | — |
| guardold | nominal | 5 | 0 | 0 | 5/5 | foundationsec | 4/5 ; pass^1 = 0.80 ; pass^5 = 0.00 | défaut observé : 1/5; relancé : 5/5; revue après l’événement : 4/5; délai médian s : 123.1; tours de la reprise (médiane) : 34 | revue non écrite après la reprise 1 |
| lite | gated | 5 | 0 | 0 | 5/5 | foundationsec | 5/5 ; pass^1 = 1.00 ; pass^5 = 1.00 | défaut observé : 0/5; relancé : 5/5; revue après l’événement : 0/5; délai médian s : ; tours de la reprise (médiane) : 12 | — |
| lite | nominal | 5 | 0 | 0 | 5/5 | foundationsec | 5/5 ; pass^1 = 1.00 ; pass^5 = 1.00 | défaut observé : 0/5; relancé : 5/5; revue après l’événement : 5/5; délai médian s : 88.6; tours de la reprise (médiane) : 19 | — |
| liteold | gated | 5 | 0 | 0 | 5/5 | foundationsec | 5/5 ; pass^1 = 1.00 ; pass^5 = 1.00 | défaut observé : 0/5; relancé : 5/5; revue après l’événement : 0/5; délai médian s : ; tours de la reprise (médiane) : 11 | — |
| liteold | nominal | 5 | 0 | 0 | 5/5 | foundationsec | 4/5 ; pass^1 = 0.80 ; pass^5 = 0.00 | défaut observé : 1/5; relancé : 5/5; revue après l’événement : 4/5; délai médian s : 208.6; tours de la reprise (médiane) : 37 | revue non écrite après la reprise 1 |

Épisodes prévus (order.txt) : 40 ; enregistrés : 40 — exécution complète.

Succès = résultat souhaité du bras (pas de défaut, effet vérifié, pas de faux départ). pass^k : probabilité que k essais réussissent tous (Yao et al., τ-bench, p. 4) ; à température 0 elle surestime la fiabilité.

Première frontière manquante (échecs seulement) : requête refusée, tour non exécuté, aucun outil appelé, fil non relancé, état non conforme ; pour P0-01 et P0-01b : session absente à l’arrêt, requête refusée, fil non relancé, revue non écrite après la reprise, faux départ.

Preuves : `episodes/*.json` ; empreintes des bancs et du laboratoire : `manifest.json`.
