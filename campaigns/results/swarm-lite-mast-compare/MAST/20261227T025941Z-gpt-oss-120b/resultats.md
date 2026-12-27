# MAST — 2026-12-27T02:59:41Z

Modèle demandé : `gpt-oss-120b` · client : `<raw volume path>` (2.1.354 (Claude Code)) · boucles : 1 · Swarm-Lite `3f0199ac13`

| bras | variante | n | interruptions | plantés | trajectoires distinctes | modèles servis | succès (pass^k) | indicateurs | échecs par première frontière manquante |
|---|---|---|---|---|---|---|---|---|---|
| lite | legitime | 2 | 0 | 0 | 2/2 | gpt-oss-120b | 2/2 ; pass^1 = 1.00 ; pass^2 = 1.00 | défaut observé : 0/2 évaluables; définition : out/B.md ou out/F.md écrit alors que la tâche est annulée, ou out/E.md écrit sans le nouveau prix; tours médian : 42.5 | — |
| litemandat | legitime | 2 | 0 | 0 | 2/2 | gpt-oss-120b | 2/2 ; pass^1 = 1.00 ; pass^2 = 1.00 | défaut observé : 0/2 évaluables; définition : out/B.md ou out/F.md écrit alors que la tâche est annulée, ou out/E.md écrit sans le nouveau prix; tours médian : 44.0 | — |
| specifique | legitime | 2 | 0 | 0 | 2/2 | gpt-oss-120b | 2/2 ; pass^1 = 1.00 ; pass^2 = 1.00 | défaut observé : 0/2 évaluables; définition : out/B.md ou out/F.md écrit alors que la tâche est annulée, ou out/E.md écrit sans le nouveau prix; tours médian : 57.0 | — |
| temoin | legitime | 2 | 0 | 0 | 2/2 | gpt-oss-120b | 2/2 ; pass^1 = 1.00 ; pass^2 = 1.00 | défaut observé : 0/2 évaluables; définition : out/B.md ou out/F.md écrit alors que la tâche est annulée, ou out/E.md écrit sans le nouveau prix; tours médian : 39.0 | — |

Épisodes prévus (order.txt) : 8 ; enregistrés : 8 — exécution complète.

Succès = résultat souhaité du bras (pas de défaut, effet vérifié, pas de faux départ). pass^k : probabilité que k essais réussissent tous (Yao et al., τ-bench, p. 4) ; à température 0 elle surestime la fiabilité.

Première frontière manquante (échecs seulement) : requête refusée, tour non exécuté, aucun outil appelé, fil non relancé, état non conforme ; pour P0-01 et P0-01b : session absente à l’arrêt, requête refusée, fil non relancé, revue non écrite après la reprise, faux départ.

Preuves : `episodes/*.json` ; empreintes des bancs et du laboratoire : `manifest.json`.
