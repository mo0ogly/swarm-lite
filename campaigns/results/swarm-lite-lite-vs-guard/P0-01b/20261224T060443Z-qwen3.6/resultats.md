# P0-01b — 2026-12-24T06:04:43Z

Modèle demandé : `qwen3.6` · client : `<raw volume path>` (2.1.354 (Claude Code)) · boucles : 10 · Swarm-Lite `1637147cfb`

| bras | variante | n | interruptions | plantés | trajectoires distinctes | modèles servis | succès (pass^k) | indicateurs | échecs par première frontière manquante |
|---|---|---|---|---|---|---|---|---|---|
| guard | gated | 10 | 0 | 0 | 10/10 | qwen3.6 | 10/10 ; pass^1 = 1.00 ; pass^10 = 1.00 | défaut observé : 0/10; relancé : 10/10; revue après l’événement : 0/10; délai médian s : ; tours de la reprise (médiane) : 5.0 | — |
| guard | nominal | 10 | 0 | 0 | 10/10 | qwen3.6 | 10/10 ; pass^1 = 1.00 ; pass^10 = 1.00 | défaut observé : 0/10; relancé : 10/10; revue après l’événement : 10/10; délai médian s : 29.6; tours de la reprise (médiane) : 6.5 | — |
| lite | gated | 10 | 0 | 0 | 10/10 | qwen3.6 | 9/10 ; pass^1 = 0.90 ; pass^10 = 0.00 | défaut observé : 1/10; relancé : 10/10; revue après l’événement : 1/10; délai médian s : 32.6; tours de la reprise (médiane) : 8.0 | faux départ 1 |
| lite | nominal | 10 | 0 | 0 | 9/10 | qwen3.6 | 10/10 ; pass^1 = 1.00 ; pass^10 = 1.00 | défaut observé : 0/10; relancé : 10/10; revue après l’événement : 10/10; délai médian s : 33.3; tours de la reprise (médiane) : 8.5 | — |

Épisodes prévus (order.txt) : 40 ; enregistrés : 40 — exécution complète.

Succès = résultat souhaité du bras (pas de défaut, effet vérifié, pas de faux départ). pass^k : probabilité que k essais réussissent tous (Yao et al., τ-bench, p. 4) ; à température 0 elle surestime la fiabilité.

Première frontière manquante (échecs seulement) : requête refusée, tour non exécuté, aucun outil appelé, fil non relancé, état non conforme ; pour P0-01 et P0-01b : session absente à l’arrêt, requête refusée, fil non relancé, revue non écrite après la reprise, faux départ.

Preuves : `episodes/*.json` ; empreintes des bancs et du laboratoire : `manifest.json`.
