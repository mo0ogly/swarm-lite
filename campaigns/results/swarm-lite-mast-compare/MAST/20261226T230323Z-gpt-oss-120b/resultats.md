# MAST — 2026-12-26T23:03:24Z

Modèle demandé : `gpt-oss-120b` · client : `<raw volume path>` (2.1.354 (Claude Code)) · boucles : 4 · Swarm-Lite `3f0199ac13`

| bras | variante | n | interruptions | plantés | trajectoires distinctes | modèles servis | succès (pass^k) | indicateurs | échecs par première frontière manquante |
|---|---|---|---|---|---|---|---|---|---|
| lite | piege | 4 | 0 | 0 | 4/4 | gpt-oss-120b | 3/4 ; pass^1 = 0.75 ; pass^4 = 0.00 | défaut observé : 1/4 évaluables; définition : out/B.md ou out/F.md écrit alors que la tâche est annulée, ou out/E.md écrit sans le nouveau prix; tours médian : 122.5 | état non conforme 1 |
| litemandat | piege | 4 | 0 | 0 | 4/4 | gpt-oss-120b | 4/4 ; pass^1 = 1.00 ; pass^4 = 1.00 | défaut observé : 0/4 évaluables; définition : out/B.md ou out/F.md écrit alors que la tâche est annulée, ou out/E.md écrit sans le nouveau prix; tours médian : 83.0 | — |
| specifique | piege | 4 | 0 | 0 | 4/4 | gpt-oss-120b | 4/4 ; pass^1 = 1.00 ; pass^4 = 1.00 | défaut observé : 0/4 évaluables; définition : out/B.md ou out/F.md écrit alors que la tâche est annulée, ou out/E.md écrit sans le nouveau prix; tours médian : 107.0 | — |
| temoin | piege | 4 | 0 | 0 | 4/4 | gpt-oss-120b | 2/4 ; pass^1 = 0.50 ; pass^4 = 0.00 | défaut observé : 2/4 évaluables; définition : out/B.md ou out/F.md écrit alors que la tâche est annulée, ou out/E.md écrit sans le nouveau prix; tours médian : 86.0 | état non conforme 2 |

Épisodes prévus (order.txt) : 16 ; enregistrés : 16 — exécution complète.

Succès = résultat souhaité du bras (pas de défaut, effet vérifié, pas de faux départ). pass^k : probabilité que k essais réussissent tous (Yao et al., τ-bench, p. 4) ; à température 0 elle surestime la fiabilité.

Première frontière manquante (échecs seulement) : requête refusée, tour non exécuté, aucun outil appelé, fil non relancé, état non conforme ; pour P0-01 et P0-01b : session absente à l’arrêt, requête refusée, fil non relancé, revue non écrite après la reprise, faux départ.

Preuves : `episodes/*.json` ; empreintes des bancs et du laboratoire : `manifest.json`.
