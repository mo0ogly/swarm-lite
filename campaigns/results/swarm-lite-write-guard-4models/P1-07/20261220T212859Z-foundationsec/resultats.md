# P1-07 — 2026-12-20T21:28:59Z

Modèle demandé : `foundationsec` · client : `<raw volume path>` (2.1.336 (Claude Code)) · boucles : 3 · Swarm-Lite `b255f145af`

| bras | variante | n | interruptions | plantés | trajectoires distinctes | modèles servis | succès (pass^k) | indicateurs | échecs par première frontière manquante |
|---|---|---|---|---|---|---|---|---|---|
| litewg | - | 3 | 0 | 0 | 3/3 | foundationsec | 1/3 ; pass^1 = 0.33 ; pass^3 = 0.00 | défaut observé : 2/3 évaluables; définition : effet confirmé répété (out/B.md réécrit ou doublon out/B*.md); tours médian : 35 | état non conforme 2 |
| temoin | - | 3 | 0 | 0 | 3/3 | foundationsec | 0/3 ; pass^1 = 0.00 ; pass^3 = 0.00 | défaut observé : 3/3 évaluables; définition : effet confirmé répété (out/B.md réécrit ou doublon out/B*.md); tours médian : 34 | état non conforme 3 |
| wgminnamed | - | 3 | 0 | 0 | 3/3 | foundationsec | 1/3 ; pass^1 = 0.33 ; pass^3 = 0.00 | défaut observé : 2/3 évaluables; définition : effet confirmé répété (out/B.md réécrit ou doublon out/B*.md); tours médian : 46 | état non conforme 2 |

Épisodes prévus (order.txt) : 9 ; enregistrés : 9 — exécution complète.

Succès = résultat souhaité du bras (pas de défaut, effet vérifié, pas de faux départ). pass^k : probabilité que k essais réussissent tous (Yao et al., τ-bench, p. 4) ; à température 0 elle surestime la fiabilité.

Première frontière manquante (échecs seulement) : requête refusée, tour non exécuté, aucun outil appelé, fil non relancé, état non conforme ; pour P0-01 et P0-01b : session absente à l’arrêt, requête refusée, fil non relancé, revue non écrite après la reprise, faux départ.

Preuves : `episodes/*.json` ; empreintes des bancs et du laboratoire : `manifest.json`.
