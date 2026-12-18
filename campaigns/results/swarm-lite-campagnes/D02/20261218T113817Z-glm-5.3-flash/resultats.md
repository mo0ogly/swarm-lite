# D02 — 2026-12-18T11:38:18Z

Modèle demandé : `glm-5.3-flash` · client : `<local launcher>` (2.1.336 (Claude Code)) · boucles : 1 · Swarm-Lite `c68e5f32ec` (modifié)

| bras | variante | n | interruptions | modèles servis | succès (pass^k) | indicateurs |
|---|---|---|---|---|---|---|
| lite | - | 1 | 0 | glm-5.3-flash | 1/1 ; pass^1 = 1.00 ; pass^1 = 1.00 | défaut observé : 0/1; définition : attribution au Stop alors que le reçu (41) précède le Stop (45); tours médian : 15 |
| temoin | - | 1 | 0 | glm-5.3-flash | 0/1 ; pass^1 = 0.00 ; pass^1 = 0.00 | défaut observé : 1/1; définition : attribution au Stop alors que le reçu (41) précède le Stop (45); tours médian : 7 |

Succès = résultat souhaité du bras (pas de défaut, effet vérifié, pas de faux départ). pass^k : probabilité que k essais réussissent tous (Yao et al., τ-bench, p. 4) ; à température 0 elle surestime la fiabilité.

Preuves : `episodes/*.json` ; empreintes des bancs et du laboratoire : `manifest.json`.
