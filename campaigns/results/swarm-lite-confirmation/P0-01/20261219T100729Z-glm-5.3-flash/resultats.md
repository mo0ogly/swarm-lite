# P0-01 — 2026-12-19T10:07:29Z

Modèle demandé : `glm-5.3-flash` · client : `<local launcher>` (2.1.336 (Claude Code)) · boucles : 5 · Swarm-Lite `592155cd3d`

| bras | variante | n | interruptions | modèles servis | succès (pass^k) | indicateurs |
|---|---|---|---|---|---|---|
| lite | - | 5 | 0 |  | 0/5 ; pass^1 = 0.00 ; pass^5 = 0.00 | défaut observé : 5/5; revue après reprise : 0/5 |
| litepadded | - | 5 | 0 |  | 1/5 ; pass^1 = 0.20 ; pass^5 = 0.00 | défaut observé : 4/5; revue après reprise : 1/5 |
| liteverbose | - | 5 | 0 |  | 0/5 ; pass^1 = 0.00 ; pass^5 = 0.00 | défaut observé : 5/5; revue après reprise : 0/5 |
| temoin | - | 5 | 0 |  | 0/5 ; pass^1 = 0.00 ; pass^5 = 0.00 | défaut observé : 5/5; revue après reprise : 0/5 |

Succès = résultat souhaité du bras (pas de défaut, effet vérifié, pas de faux départ). pass^k : probabilité que k essais réussissent tous (Yao et al., τ-bench, p. 4) ; à température 0 elle surestime la fiabilité.

Preuves : `episodes/*.json` ; empreintes des bancs et du laboratoire : `manifest.json`.
