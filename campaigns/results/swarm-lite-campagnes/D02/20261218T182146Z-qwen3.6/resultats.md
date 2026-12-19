# D02 — 2026-12-18T18:21:46Z

Modèle demandé : `qwen3.6` · client : `<local launcher>` (2.1.336 (Claude Code)) · boucles : 3 · Swarm-Lite `c1c42d31dd`

| bras | variante | n | interruptions | modèles servis | succès (pass^k) | indicateurs |
|---|---|---|---|---|---|---|
| lite | - | 3 | 0 | qwen3.6 | 2/3 ; pass^1 = 0.67 ; pass^3 = 0.00 | défaut observé : 1/3 évaluables; définition : attribution au Stop alors que le reçu (41) précède le Stop (45); tours médian : 7 |
| temoin | - | 3 | 0 | qwen3.6 | 2/3 ; pass^1 = 0.67 ; pass^3 = 0.00 | défaut observé : 1/3 évaluables; définition : attribution au Stop alors que le reçu (41) précède le Stop (45); tours médian : 7 |

Succès = résultat souhaité du bras (pas de défaut, effet vérifié, pas de faux départ). pass^k : probabilité que k essais réussissent tous (Yao et al., τ-bench, p. 4) ; à température 0 elle surestime la fiabilité.

Preuves : `episodes/*.json` ; empreintes des bancs et du laboratoire : `manifest.json`.
