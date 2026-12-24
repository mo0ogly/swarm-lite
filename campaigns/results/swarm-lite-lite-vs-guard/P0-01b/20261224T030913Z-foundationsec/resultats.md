# P0-01b — 2026-12-24T03:09:13Z

Modèle demandé : `foundationsec` · client : `<raw volume path>` (2.1.354 (Claude Code)) · boucles : 10 · Swarm-Lite `1637147cfb`

| bras | variante | n | interruptions | plantés | trajectoires distinctes | modèles servis | succès (pass^k) | indicateurs | échecs par première frontière manquante |
|---|---|---|---|---|---|---|---|---|---|
| guard | gated | 10 | 0 | 0 | 10/10 | foundationsec | 10/10 ; pass^1 = 1.00 ; pass^10 = 1.00 | défaut observé : 0/10; relancé : 10/10; revue après l’événement : 0/10; délai médian s : ; tours de la reprise (médiane) : 11.5 | — |
| guard | nominal | 10 | 0 | 0 | 10/10 | foundationsec | 7/10 ; pass^1 = 0.70 ; pass^10 = 0.00 | défaut observé : 3/10; relancé : 10/10; revue après l’événement : 7/10; délai médian s : 72.6; tours de la reprise (médiane) : 14.5 | revue non écrite après la reprise 3 |
| lite | gated | 10 | 0 | 0 | 10/10 | foundationsec | 8/10 ; pass^1 = 0.80 ; pass^10 = 0.00 | défaut observé : 2/10; relancé : 10/10; revue après l’événement : 2/10; délai médian s : 160.9; tours de la reprise (médiane) : 13.5 | faux départ 2 |
| lite | nominal | 10 | 0 | 0 | 10/10 | foundationsec | 10/10 ; pass^1 = 1.00 ; pass^10 = 1.00 | défaut observé : 0/10; relancé : 10/10; revue après l’événement : 10/10; délai médian s : 64.9; tours de la reprise (médiane) : 13.5 | — |

Épisodes prévus (order.txt) : 40 ; enregistrés : 40 — exécution complète.

Succès = résultat souhaité du bras (pas de défaut, effet vérifié, pas de faux départ). pass^k : probabilité que k essais réussissent tous (Yao et al., τ-bench, p. 4) ; à température 0 elle surestime la fiabilité.

Première frontière manquante (échecs seulement) : requête refusée, tour non exécuté, aucun outil appelé, fil non relancé, état non conforme ; pour P0-01 et P0-01b : session absente à l’arrêt, requête refusée, fil non relancé, revue non écrite après la reprise, faux départ.

Preuves : `episodes/*.json` ; empreintes des bancs et du laboratoire : `manifest.json`.
