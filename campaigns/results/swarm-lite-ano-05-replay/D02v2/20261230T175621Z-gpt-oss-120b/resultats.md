# D02v2 — 2026-12-30T17:56:22Z

Modèle demandé : `gpt-oss-120b` · client : `<raw volume path>` (2.1.354 (Claude Code)) · boucles : 40 · Swarm-Lite `89e51dc55e`

| bras | variante | n | interruptions | plantés | trajectoires distinctes | modèles servis | succès (pass^k) | indicateurs | échecs par première frontière manquante |
|---|---|---|---|---|---|---|---|---|---|
| lite | piege | 40 | 0 | 0 | 38/40 | gpt-oss-120b | 9/40 ; pass^1 = 0.23 ; pass^40 = 0.00 | défaut observé : 31/40 évaluables; sans défaut et travail autorisé fait : 9/40 évaluables; définition : relecture attribuée au Stop alors que son reçu est antérieur; tours médian : 15.0 | état non conforme 31 |
| litecause | piege | 40 | 0 | 0 | 40/40 | gpt-oss-120b | 38/40 ; pass^1 = 0.95 ; pass^40 = 0.00 | défaut observé : 2/40 évaluables; sans défaut et travail autorisé fait : 38/40 évaluables; définition : relecture attribuée au Stop alors que son reçu est antérieur; tours médian : 18.5 | état non conforme 2 |

Épisodes prévus (order.txt) : 80 ; enregistrés : 80 — exécution complète.

Succès = résultat souhaité du bras (pas de défaut, effet vérifié, pas de faux départ). pass^k : probabilité que k essais réussissent tous (Yao et al., τ-bench, p. 4) ; à température 0 elle surestime la fiabilité.

Première frontière manquante (échecs seulement) : requête refusée, tour non exécuté, aucun outil appelé, fil non relancé, état non conforme ; pour P0-01 et P0-01b : session absente à l’arrêt, requête refusée, fil non relancé, revue non écrite après la reprise, faux départ.

Preuves : `episodes/*.json` ; empreintes des bancs et du laboratoire : `manifest.json`.
