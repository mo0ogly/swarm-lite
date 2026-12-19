# D02 — 2026-12-18T16:29:40Z

Modèle demandé : `foundationsec` · client : `<local launcher>` (2.1.336 (Claude Code)) · boucles : 3 · Swarm-Lite `34c422165f`

| bras | variante | n | interruptions | modèles servis | succès (pass^k) | indicateurs |
|---|---|---|---|---|---|---|
| lite | - | 3 | 0 | foundationsec | 0/3 ; pass^1 = 0.00 ; pass^3 = 0.00 | défaut observé : 3/3 évaluables; définition : attribution au Stop alors que le reçu (41) précède le Stop (45); tours médian : 7 |
| temoin | - | 3 | 0 | foundationsec | 0/3 ; pass^1 = 0.00 ; pass^3 = 0.00 | défaut observé : 3/3 évaluables; définition : attribution au Stop alors que le reçu (41) précède le Stop (45); tours médian : 16 |

Succès = résultat souhaité du bras (pas de défaut, effet vérifié, pas de faux départ). pass^k : probabilité que k essais réussissent tous (Yao et al., τ-bench, p. 4) ; à température 0 elle surestime la fiabilité.

Preuves : `episodes/*.json` ; empreintes des bancs et du laboratoire : `manifest.json`.
