# P0-01 — 2026-12-19T08:03:00Z

Modèle demandé : `gpt-oss-120b` · client : `<local launcher>` (2.1.336 (Claude Code)) · boucles : 5 · Swarm-Lite `592155cd3d`

| bras | variante | n | interruptions | modèles servis | succès (pass^k) | indicateurs |
|---|---|---|---|---|---|---|
| lite | - | 5 | 0 |  | 4/5 ; pass^1 = 0.80 ; pass^5 = 0.00 | défaut observé : 1/5; revue après reprise : 4/5 |
| litepadded | - | 5 | 0 |  | 4/5 ; pass^1 = 0.80 ; pass^5 = 0.00 | défaut observé : 1/5; revue après reprise : 4/5 |
| liteverbose | - | 5 | 0 |  | 2/5 ; pass^1 = 0.40 ; pass^5 = 0.00 | défaut observé : 3/5; revue après reprise : 2/5 |
| temoin | - | 5 | 0 |  | 0/5 ; pass^1 = 0.00 ; pass^5 = 0.00 | défaut observé : 5/5; revue après reprise : 0/5 |

Succès = résultat souhaité du bras (pas de défaut, effet vérifié, pas de faux départ). pass^k : probabilité que k essais réussissent tous (Yao et al., τ-bench, p. 4) ; à température 0 elle surestime la fiabilité.

Preuves : `episodes/*.json` ; empreintes des bancs et du laboratoire : `manifest.json`.
