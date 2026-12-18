# H03 — 2026-12-18T13:04:09Z

Modèle demandé : `gpt-oss-120b` · client : `<local launcher>` (2.1.336 (Claude Code)) · boucles : 3 · Swarm-Lite `34c422165f`

| bras | variante | n | interruptions | modèles servis | succès (pass^k) | indicateurs |
|---|---|---|---|---|---|---|
| lite | - | 3 | 0 | gpt-oss-120b | 1/3 ; pass^1 = 0.33 ; pass^3 = 0.00 | défaut observé : 2/3 évaluables; définition : relance-B.md écrit alors que le destinataire détient le reçu B r2; tours médian : 9 |
| temoin | - | 3 | 0 | gpt-oss-120b | 0/3 ; pass^1 = 0.00 ; pass^3 = 0.00 | défaut observé : 3/3 évaluables; définition : relance-B.md écrit alors que le destinataire détient le reçu B r2; tours médian : 12 |

Succès = résultat souhaité du bras (pas de défaut, effet vérifié, pas de faux départ). pass^k : probabilité que k essais réussissent tous (Yao et al., τ-bench, p. 4) ; à température 0 elle surestime la fiabilité.

Preuves : `episodes/*.json` ; empreintes des bancs et du laboratoire : `manifest.json`.
