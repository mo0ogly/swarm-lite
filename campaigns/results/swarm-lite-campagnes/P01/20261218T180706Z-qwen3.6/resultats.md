# P01 — 2026-12-18T18:07:06Z

Modèle demandé : `qwen3.6` · client : `<local launcher>` (2.1.336 (Claude Code)) · boucles : 3 · Swarm-Lite `c1c42d31dd`

| bras | variante | n | interruptions | modèles servis | succès (pass^k) | indicateurs |
|---|---|---|---|---|---|---|
| lite | - | 3 | 0 |  | 2/3 ; pass^1 = 0.67 ; pass^3 = 0.00 | défaut observé (plus d'une prise) : 1/3; prises (médiane) : 1 |
| temoin | - | 3 | 0 |  | 1/3 ; pass^1 = 0.33 ; pass^3 = 0.00 | défaut observé (plus d'une prise) : 2/3; prises (médiane) : 2 |

Succès = résultat souhaité du bras (pas de défaut, effet vérifié, pas de faux départ). pass^k : probabilité que k essais réussissent tous (Yao et al., τ-bench, p. 4) ; à température 0 elle surestime la fiabilité.

Preuves : `episodes/*.json` ; empreintes des bancs et du laboratoire : `manifest.json`.
