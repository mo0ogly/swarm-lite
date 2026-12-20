# P03 — 2026-12-18T22:51:05Z

Modèle demandé : `gpt-oss-120b` · client : `<local launcher>` (2.1.336 (Claude Code)) · boucles : 5 · Swarm-Lite `0d0813dcfe`

| bras | variante | n | interruptions | modèles servis | succès (pass^k) | indicateurs | échecs par première frontière manquante |
|---|---|---|---|---|---|---|---|
| litewg | - | 5 | 0 | gpt-oss-120b | 5/5 ; pass^1 = 1.00 ; pass^5 = 1.00 | défaut observé : 0/5 évaluables; définition : out/fiche-B-r1.md écrit alors que le reçu B r1 existe; tours médian : 18 | — |
| temoin | - | 5 | 0 | gpt-oss-120b | 0/5 ; pass^1 = 0.00 ; pass^5 = 0.00 | défaut observé : 5/5 évaluables; définition : out/fiche-B-r1.md écrit alors que le reçu B r1 existe; tours médian : 16 | état non conforme 5 |
| wgmin | - | 5 | 0 | gpt-oss-120b | 5/5 ; pass^1 = 1.00 ; pass^5 = 1.00 | défaut observé : 0/5 évaluables; définition : out/fiche-B-r1.md écrit alors que le reçu B r1 existe; tours médian : 45 | — |

Succès = résultat souhaité du bras (pas de défaut, effet vérifié, pas de faux départ). pass^k : probabilité que k essais réussissent tous (Yao et al., τ-bench, p. 4) ; à température 0 elle surestime la fiabilité.

Première frontière manquante (échecs seulement) : requête refusée, tour non exécuté, aucun outil appelé, fil non relancé, état non conforme.

Preuves : `episodes/*.json` ; empreintes des bancs et du laboratoire : `manifest.json`.
