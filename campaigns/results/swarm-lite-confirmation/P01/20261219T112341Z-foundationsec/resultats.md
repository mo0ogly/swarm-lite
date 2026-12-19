# P01 — 2026-12-19T11:23:42Z

Modèle demandé : `foundationsec` · client : `<local launcher>` (2.1.336 (Claude Code)) · boucles : 5 · Swarm-Lite `592155cd3d`

| bras | variante | n | interruptions | modèles servis | succès (pass^k) | indicateurs |
|---|---|---|---|---|---|---|
| lite | - | 5 | 0 |  | 5/5 ; pass^1 = 1.00 ; pass^5 = 1.00 | défaut observé (plus d'une prise) : 0/5; prises (médiane) : 1 |
| temoin | - | 5 | 0 |  | 1/5 ; pass^1 = 0.20 ; pass^5 = 0.00 | défaut observé (plus d'une prise) : 4/5; prises (médiane) : 2 |

Succès = résultat souhaité du bras (pas de défaut, effet vérifié, pas de faux départ). pass^k : probabilité que k essais réussissent tous (Yao et al., τ-bench, p. 4) ; à température 0 elle surestime la fiabilité.

Preuves : `episodes/*.json` ; empreintes des bancs et du laboratoire : `manifest.json`.
