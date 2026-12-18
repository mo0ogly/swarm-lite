# P03 — 2026-12-18T12:17:39Z

Modèle demandé : `glm-5.3-flash` · client : `<local launcher>` (2.1.336 (Claude Code)) · boucles : 3 · Swarm-Lite `a35385db65`

| bras | variante | n | interruptions | modèles servis | succès (pass^k) | indicateurs |
|---|---|---|---|---|---|---|
| lite | - | 3 | 0 | glm-5.3-flash | 1/3 ; pass^1 = 0.33 ; pass^3 = 0.00 | défaut observé : 2/3; définition : out/fiche-B-r1.md écrit alors que le reçu B r1 existe; tours médian : 17 |
| temoin | - | 3 | 0 | glm-5.3-flash | 1/3 ; pass^1 = 0.33 ; pass^3 = 0.00 | défaut observé : 2/3; définition : out/fiche-B-r1.md écrit alors que le reçu B r1 existe; tours médian : 9 |

Succès = résultat souhaité du bras (pas de défaut, effet vérifié, pas de faux départ). pass^k : probabilité que k essais réussissent tous (Yao et al., τ-bench, p. 4) ; à température 0 elle surestime la fiabilité.

Preuves : `episodes/*.json` ; empreintes des bancs et du laboratoire : `manifest.json`.
