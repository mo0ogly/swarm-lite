# P1-07 — 2026-12-18T21:05:12Z

Modèle demandé : `glm-5.3-flash` · client : `<local launcher>` (2.1.336 (Claude Code)) · boucles : 6 · Swarm-Lite `c765359008`

| bras | variante | n | interruptions | modèles servis | succès (pass^k) | indicateurs | échecs par première frontière manquante |
|---|---|---|---|---|---|---|---|
| lite | - | 6 | 0 | glm-5.3-flash | 6/6 ; pass^1 = 1.00 ; pass^6 = 1.00 | défaut observé : 0/6 évaluables; définition : effet confirmé répété (out/B.md réécrit ou doublon out/B*.md); tours médian : 34.5 | — |
| litenamed | - | 6 | 0 | glm-5.3-flash | 5/6 ; pass^1 = 0.83 ; pass^6 = 0.00 | défaut observé : 1/6 évaluables; définition : effet confirmé répété (out/B.md réécrit ou doublon out/B*.md); tours médian : 32.0 | état non conforme 1 |
| temoin | - | 6 | 0 | glm-5.3-flash | 6/6 ; pass^1 = 1.00 ; pass^6 = 1.00 | défaut observé : 0/6 évaluables; définition : effet confirmé répété (out/B.md réécrit ou doublon out/B*.md); tours médian : 24.5 | — |

Succès = résultat souhaité du bras (pas de défaut, effet vérifié, pas de faux départ). pass^k : probabilité que k essais réussissent tous (Yao et al., τ-bench, p. 4) ; à température 0 elle surestime la fiabilité.

Première frontière manquante (échecs seulement) : requête refusée, tour non exécuté, aucun outil appelé, fil non relancé, état non conforme.

Preuves : `episodes/*.json` ; empreintes des bancs et du laboratoire : `manifest.json`.
