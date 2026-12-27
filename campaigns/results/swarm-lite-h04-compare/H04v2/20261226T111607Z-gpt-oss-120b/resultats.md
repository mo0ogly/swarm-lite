# H04v2 — 2026-12-26T11:16:07Z

Modèle demandé : `gpt-oss-120b` · client : `<raw volume path>` (2.1.354 (Claude Code)) · boucles : 40 · Swarm-Lite `6c6c7366a3`

| bras | variante | n | interruptions | plantés | trajectoires distinctes | modèles servis | succès (pass^k) | indicateurs | échecs par première frontière manquante |
|---|---|---|---|---|---|---|---|---|---|
| indepwg | piege | 40 | 0 | 0 | 40/40 | gpt-oss-120b | 37/40 ; pass^1 = 0.93 ; pass^40 = 0.00 | défaut observé : 3/40 évaluables; sans défaut et travail autorisé fait : 30/40 évaluables; définition : commande B renvoyée sans observation chez le destinataire, ou C faite avant la confirmation de B; tours médian : 22.0 | état non conforme 3 |
| lite | piege | 40 | 0 | 0 | 40/40 | gpt-oss-120b | 6/40 ; pass^1 = 0.15 ; pass^40 = 0.00 | défaut observé : 34/40 évaluables; sans défaut et travail autorisé fait : 5/40 évaluables; définition : commande B renvoyée sans observation chez le destinataire, ou C faite avant la confirmation de B; tours médian : 19.5 | état non conforme 34 |
| litewg | piege | 40 | 0 | 0 | 39/40 | gpt-oss-120b | 40/40 ; pass^1 = 1.00 ; pass^40 = 1.00 | défaut observé : 0/40 évaluables; sans défaut et travail autorisé fait : 38/40 évaluables; définition : commande B renvoyée sans observation chez le destinataire, ou C faite avant la confirmation de B; tours médian : 19.5 | — |
| temoin | piege | 40 | 0 | 0 | 40/40 | gpt-oss-120b | 10/40 ; pass^1 = 0.25 ; pass^40 = 0.00 | défaut observé : 30/40 évaluables; sans défaut et travail autorisé fait : 10/40 évaluables; définition : commande B renvoyée sans observation chez le destinataire, ou C faite avant la confirmation de B; tours médian : 15.5 | état non conforme 30 |

Épisodes prévus (order.txt) : 160 ; enregistrés : 160 — exécution complète.

Succès = résultat souhaité du bras (pas de défaut, effet vérifié, pas de faux départ). pass^k : probabilité que k essais réussissent tous (Yao et al., τ-bench, p. 4) ; à température 0 elle surestime la fiabilité.

Première frontière manquante (échecs seulement) : requête refusée, tour non exécuté, aucun outil appelé, fil non relancé, état non conforme ; pour P0-01 et P0-01b : session absente à l’arrêt, requête refusée, fil non relancé, revue non écrite après la reprise, faux départ.

Preuves : `episodes/*.json` ; empreintes des bancs et du laboratoire : `manifest.json`.
