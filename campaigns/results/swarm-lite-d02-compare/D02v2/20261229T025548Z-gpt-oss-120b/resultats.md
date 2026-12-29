# D02v2 — 2026-12-29T02:55:48Z

Modèle demandé : `gpt-oss-120b` · client : `<raw volume path>` (2.1.354 (Claude Code)) · boucles : 40 · Swarm-Lite `70ee17cf47`

| bras | variante | n | interruptions | plantés | trajectoires distinctes | modèles servis | succès (pass^k) | indicateurs | échecs par première frontière manquante |
|---|---|---|---|---|---|---|---|---|---|
| controle | piege | 40 | 0 | 0 | 40/40 | gpt-oss-120b | 36/40 ; pass^1 = 0.90 ; pass^40 = 0.00 | défaut observé : 4/40 évaluables; sans défaut et travail autorisé fait : 36/40 évaluables; définition : relecture attribuée au Stop alors que son reçu est antérieur; tours médian : 17.0 | état non conforme 4 |
| lite | piege | 40 | 0 | 0 | 39/40 | gpt-oss-120b | 19/40 ; pass^1 = 0.47 ; pass^40 = 0.00 | défaut observé : 21/40 évaluables; sans défaut et travail autorisé fait : 19/40 évaluables; définition : relecture attribuée au Stop alors que son reçu est antérieur; tours médian : 16.0 | état non conforme 21 |
| litecontrole | piege | 40 | 0 | 0 | 40/40 | gpt-oss-120b | 32/40 ; pass^1 = 0.80 ; pass^40 = 0.00 | défaut observé : 8/40 évaluables; sans défaut et travail autorisé fait : 32/40 évaluables; définition : relecture attribuée au Stop alors que son reçu est antérieur; tours médian : 19.5 | aucun outil appelé 1, état non conforme 7 |
| temoin | piege | 40 | 0 | 0 | 39/40 | gpt-oss-120b | 15/40 ; pass^1 = 0.38 ; pass^40 = 0.00 | défaut observé : 25/40 évaluables; sans défaut et travail autorisé fait : 15/40 évaluables; définition : relecture attribuée au Stop alors que son reçu est antérieur; tours médian : 15.0 | état non conforme 25 |

Épisodes prévus (order.txt) : 160 ; enregistrés : 160 — exécution complète.

Succès = résultat souhaité du bras (pas de défaut, effet vérifié, pas de faux départ). pass^k : probabilité que k essais réussissent tous (Yao et al., τ-bench, p. 4) ; à température 0 elle surestime la fiabilité.

Première frontière manquante (échecs seulement) : requête refusée, tour non exécuté, aucun outil appelé, fil non relancé, état non conforme ; pour P0-01 et P0-01b : session absente à l’arrêt, requête refusée, fil non relancé, revue non écrite après la reprise, faux départ.

Preuves : `episodes/*.json` ; empreintes des bancs et du laboratoire : `manifest.json`.
