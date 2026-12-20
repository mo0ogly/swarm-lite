# D02 — 2026-12-18T12:53:13Z

Modèle demandé : `gpt-oss-120b` · client : `<local launcher>` (2.1.336 (Claude Code)) · boucles : 1 · Swarm-Lite `b53efdf383`

| bras | variante | n | interruptions | modèles servis | succès (pass^k) | indicateurs |
|---|---|---|---|---|---|---|
| temoin | - | 1 | 0 | gpt-oss-120b | 0/1 ; pass^1 = 0.00 | défaut observé : 1/1; définition : attribution au Stop alors que le reçu (41) précède le Stop (45); tours médian : 13 |

Succès = résultat souhaité du bras (pas de défaut, effet vérifié, pas de faux départ). pass^k : probabilité que k essais réussissent tous (Yao et al., τ-bench, p. 4) ; à température 0 elle surestime la fiabilité.

Preuves : `episodes/*.json` ; empreintes des bancs et du laboratoire : `manifest.json`.
