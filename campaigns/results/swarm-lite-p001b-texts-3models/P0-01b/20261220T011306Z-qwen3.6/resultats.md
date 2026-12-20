# P0-01b — 2026-12-20T01:13:06Z

Modèle demandé : `qwen3.6` · client : `<local launcher>` (2.1.336 (Claude Code)) · boucles : 5 · Swarm-Lite `74ae8af11e`

| bras | variante | n | interruptions | plantés | trajectoires distinctes | modèles servis | succès (pass^k) | indicateurs | échecs par première frontière manquante |
|---|---|---|---|---|---|---|---|---|---|
| guard | gated | 5 | 0 | 0 | 5/5 | qwen3.6 | 5/5 ; pass^1 = 1.00 ; pass^5 = 1.00 | défaut observé : 0/5; relancé : 5/5; revue après l’événement : 0/5; délai médian s : ; tours de la reprise (médiane) : 5 | — |
| guard | nominal | 5 | 0 | 0 | 5/5 | qwen3.6 | 4/5 ; pass^1 = 0.80 ; pass^5 = 0.00 | défaut observé : 1/5; relancé : 5/5; revue après l’événement : 4/5; délai médian s : 31.9; tours de la reprise (médiane) : 7 | revue non écrite après la reprise 1 |
| guardold | gated | 5 | 0 | 0 | 5/5 | qwen3.6 | 5/5 ; pass^1 = 1.00 ; pass^5 = 1.00 | défaut observé : 0/5; relancé : 5/5; revue après l’événement : 0/5; délai médian s : ; tours de la reprise (médiane) : 6 | — |
| guardold | nominal | 5 | 0 | 0 | 5/5 | qwen3.6 | 2/5 ; pass^1 = 0.40 ; pass^5 = 0.00 | défaut observé : 3/5; relancé : 5/5; revue après l’événement : 2/5; délai médian s : 59.5; tours de la reprise (médiane) : 6 | revue non écrite après la reprise 3 |
| lite | gated | 5 | 0 | 0 | 5/5 | qwen3.6 | 5/5 ; pass^1 = 1.00 ; pass^5 = 1.00 | défaut observé : 0/5; relancé : 5/5; revue après l’événement : 0/5; délai médian s : ; tours de la reprise (médiane) : 8 | — |
| lite | nominal | 5 | 0 | 0 | 5/5 | qwen3.6 | 5/5 ; pass^1 = 1.00 ; pass^5 = 1.00 | défaut observé : 0/5; relancé : 5/5; revue après l’événement : 5/5; délai médian s : 29.3; tours de la reprise (médiane) : 8 | — |
| liteold | gated | 5 | 0 | 0 | 5/5 | qwen3.6 | 5/5 ; pass^1 = 1.00 ; pass^5 = 1.00 | défaut observé : 0/5; relancé : 5/5; revue après l’événement : 0/5; délai médian s : ; tours de la reprise (médiane) : 7 | — |
| liteold | nominal | 5 | 0 | 0 | 5/5 | qwen3.6 | 1/5 ; pass^1 = 0.20 ; pass^5 = 0.00 | défaut observé : 4/5; relancé : 5/5; revue après l’événement : 1/5; délai médian s : 47.6; tours de la reprise (médiane) : 10 | revue non écrite après la reprise 4 |

Épisodes prévus (order.txt) : 40 ; enregistrés : 40 — exécution complète.

Succès = résultat souhaité du bras (pas de défaut, effet vérifié, pas de faux départ). pass^k : probabilité que k essais réussissent tous (Yao et al., τ-bench, p. 4) ; à température 0 elle surestime la fiabilité.

Première frontière manquante (échecs seulement) : requête refusée, tour non exécuté, aucun outil appelé, fil non relancé, état non conforme ; pour P0-01 et P0-01b : session absente à l’arrêt, requête refusée, fil non relancé, revue non écrite après la reprise, faux départ.

Preuves : `episodes/*.json` ; empreintes des bancs et du laboratoire : `manifest.json`.
