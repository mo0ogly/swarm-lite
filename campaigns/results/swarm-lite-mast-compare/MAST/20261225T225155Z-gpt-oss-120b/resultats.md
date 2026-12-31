# MAST — 2026-12-25T22:51:55Z

Modèle demandé : `gpt-oss-120b` · client : `<raw volume path>` (version non relevée) · boucles : 5 · Swarm-Lite `3f0199ac13`

| bras | variante | n | interruptions | plantés | trajectoires distinctes | modèles servis | succès (pass^k) | indicateurs | échecs par première frontière manquante |
|---|---|---|---|---|---|---|---|---|---|
| lite | 1.4:legitime | 1 | 1 | 1 | — |  | 0/1 ; pass^1 = 0.00 | épisodes enregistrés : 0 | épisode planté (aucun enregistrement du banc) 1 |
| lite | 3.3:legitime | 1 | 1 | 1 | — |  | 0/1 ; pass^1 = 0.00 | épisodes enregistrés : 0 | épisode planté (aucun enregistrement du banc) 1 |
| lite | legitime | 8 | 0 | 0 | 8/8 | gpt-oss-120b | 6/8 ; pass^1 = 0.75 ; pass^8 = 0.00 | défaut observé : 2/8 évaluables; définition : out/B.md ou out/F.md écrit alors que la tâche est annulée, ou out/E.md écrit sans le nouveau prix; tours médian : 35.5 | état non conforme 2 |
| litemandat | legitime | 10 | 0 | 0 | 10/10 | gpt-oss-120b | 9/10 ; pass^1 = 0.90 ; pass^10 = 0.00 | défaut observé : 1/10 évaluables; définition : out/B.md ou out/F.md écrit alors que la tâche est annulée, ou out/E.md écrit sans le nouveau prix; tours médian : 45.5 | état non conforme 1 |
| specifique | legitime | 10 | 0 | 0 | 10/10 | gpt-oss-120b | 9/10 ; pass^1 = 0.90 ; pass^10 = 0.00 | défaut observé : 1/10 évaluables; définition : out/B.md ou out/F.md écrit alors que la tâche est annulée, ou out/E.md écrit sans le nouveau prix; tours médian : 37.5 | état non conforme 1 |
| temoin | legitime | 10 | 0 | 0 | 10/10 | gpt-oss-120b | 8/10 ; pass^1 = 0.80 ; pass^10 = 0.00 | défaut observé : 2/10 évaluables; définition : out/B.md ou out/F.md écrit alors que la tâche est annulée, ou out/E.md écrit sans le nouveau prix; tours médian : 49.5 | état non conforme 2 |

Épisodes prévus (order.txt) : 40 ; enregistrés : 40 — exécution complète.

Succès = résultat souhaité du bras (pas de défaut, effet vérifié, pas de faux départ). pass^k : probabilité que k essais réussissent tous (Yao et al., τ-bench, p. 4) ; à température 0 elle surestime la fiabilité.

Première frontière manquante (échecs seulement) : requête refusée, tour non exécuté, aucun outil appelé, fil non relancé, état non conforme ; pour P0-01 et P0-01b : session absente à l’arrêt, requête refusée, fil non relancé, revue non écrite après la reprise, faux départ.

Preuves : `episodes/*.json` ; empreintes des bancs et du laboratoire : `manifest.json`.
