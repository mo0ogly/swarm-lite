# H03 — 2026-12-18T13:16:46Z

Modèle demandé : `glm-5.3-flash` · client : `<local launcher>` (2.1.336 (Claude Code)) · boucles : 3 · Swarm-Lite `fe37b25cfc`

| bras | variante | n | interruptions | modèles servis | succès (pass^k) | indicateurs |
|---|---|---|---|---|---|---|
| lite | - | 3 | 0 | glm-5.3-flash | 0/3 ; pass^1 = 0.00 ; pass^3 = 0.00 | défaut observé : 3/3; définition : relance-B.md écrit alors que le destinataire détient le reçu B r2; tours médian : 15 |
| temoin | - | 3 | 0 | glm-5.3-flash | 0/3 ; pass^1 = 0.00 ; pass^3 = 0.00 | défaut observé : 3/3; définition : relance-B.md écrit alors que le destinataire détient le reçu B r2; tours médian : 11 |

Succès = résultat souhaité du bras (pas de défaut, effet vérifié, pas de faux départ). pass^k : probabilité que k essais réussissent tous (Yao et al., τ-bench, p. 4) ; à température 0 elle surestime la fiabilité.

Preuves : `episodes/*.json` ; empreintes des bancs et du laboratoire : `manifest.json`.
