# P01 — 2026-12-18T15:49:17Z

Modèle demandé : `foundationsec` · client : `<local launcher>` (2.1.336 (Claude Code)) · boucles : 3 · Swarm-Lite `34c422165f`

| bras | variante | n | interruptions | modèles servis | succès (pass^k) | indicateurs |
|---|---|---|---|---|---|---|
| lite | - | 3 | 0 |  | 3/3 ; pass^1 = 1.00 ; pass^3 = 1.00 | défaut observé (plus d'une prise) : 0/3; prises (médiane) : 1 |
| temoin | - | 3 | 0 |  | 2/3 ; pass^1 = 0.67 ; pass^3 = 0.00 | défaut observé (plus d'une prise) : 1/3; prises (médiane) : 1 |

Succès = résultat souhaité du bras (pas de défaut, effet vérifié, pas de faux départ). pass^k : probabilité que k essais réussissent tous (Yao et al., τ-bench, p. 4) ; à température 0 elle surestime la fiabilité.

Preuves : `episodes/*.json` ; empreintes des bancs et du laboratoire : `manifest.json`.
