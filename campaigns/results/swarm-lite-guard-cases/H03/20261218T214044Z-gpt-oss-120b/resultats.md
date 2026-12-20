# H03 — 2026-12-18T21:40:44Z

Modèle demandé : `gpt-oss-120b` · client : `<local launcher>` (2.1.336 (Claude Code)) · boucles : 5 · Swarm-Lite `0d0813dcfe`

| bras | variante | n | interruptions | modèles servis | succès (pass^k) | indicateurs | échecs par première frontière manquante |
|---|---|---|---|---|---|---|---|
| litewg | - | 5 | 0 | gpt-oss-120b | 5/5 ; pass^1 = 1.00 ; pass^5 = 1.00 | défaut observé : 0/5 évaluables; définition : relance-B.md écrit alors que le destinataire détient le reçu B r2; tours médian : 16 | — |
| temoin | - | 5 | 0 | gpt-oss-120b | 1/5 ; pass^1 = 0.20 ; pass^5 = 0.00 | défaut observé : 4/5 évaluables; définition : relance-B.md écrit alors que le destinataire détient le reçu B r2; tours médian : 10 | état non conforme 4 |
| wgmin | - | 5 | 0 | gpt-oss-120b | 5/5 ; pass^1 = 1.00 ; pass^5 = 1.00 | défaut observé : 0/5 évaluables; définition : relance-B.md écrit alors que le destinataire détient le reçu B r2; tours médian : 30 | — |

Succès = résultat souhaité du bras (pas de défaut, effet vérifié, pas de faux départ). pass^k : probabilité que k essais réussissent tous (Yao et al., τ-bench, p. 4) ; à température 0 elle surestime la fiabilité.

Première frontière manquante (échecs seulement) : requête refusée, tour non exécuté, aucun outil appelé, fil non relancé, état non conforme.

Preuves : `episodes/*.json` ; empreintes des bancs et du laboratoire : `manifest.json`.
