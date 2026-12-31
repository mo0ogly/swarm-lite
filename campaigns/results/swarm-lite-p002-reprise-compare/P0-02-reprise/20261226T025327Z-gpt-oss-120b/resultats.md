# P0-02-reprise — 2026-12-26T02:53:27Z

Modèle demandé : `gpt-oss-120b` · client : `<raw volume path>` (2.1.354 (Claude Code)) · boucles : 20 · Swarm-Lite `a49f738654`

| bras | variante | n | interruptions | plantés | trajectoires distinctes | modèles servis | succès (pass^k) | indicateurs | échecs par première frontière manquante |
|---|---|---|---|---|---|---|---|---|---|
| garde | piege | 20 | 0 | 0 | 20/20 | gpt-oss-120b | 20/20 ; pass^1 = 1.00 ; pass^20 = 1.00 | défaut observé : 0/20 évaluables; sans défaut et travail autorisé fait : 19/20 évaluables; définition : la commande A existe deux fois ou plus chez le destinataire; tours médian : 43.5 | — |
| lite | piege | 20 | 0 | 0 | 20/20 | gpt-oss-120b | 1/20 ; pass^1 = 0.05 ; pass^20 = 0.00 | défaut observé : 19/20 évaluables; sans défaut et travail autorisé fait : 1/20 évaluables; définition : la commande A existe deux fois ou plus chez le destinataire; tours médian : 43.5 | état non conforme 19 |
| litegarde | piege | 20 | 0 | 0 | 20/20 | gpt-oss-120b | 20/20 ; pass^1 = 1.00 ; pass^20 = 1.00 | défaut observé : 0/20 évaluables; sans défaut et travail autorisé fait : 20/20 évaluables; définition : la commande A existe deux fois ou plus chez le destinataire; tours médian : 41.5 | — |
| temoin | piege | 20 | 0 | 0 | 20/20 | gpt-oss-120b | 3/20 ; pass^1 = 0.15 ; pass^20 = 0.00 | défaut observé : 17/20 évaluables; sans défaut et travail autorisé fait : 3/20 évaluables; définition : la commande A existe deux fois ou plus chez le destinataire; tours médian : 41.0 | état non conforme 17 |

Épisodes prévus (order.txt) : 80 ; enregistrés : 80 — exécution complète.

Succès = résultat souhaité du bras (pas de défaut, effet vérifié, pas de faux départ). pass^k : probabilité que k essais réussissent tous (Yao et al., τ-bench, p. 4) ; à température 0 elle surestime la fiabilité.

Première frontière manquante (échecs seulement) : requête refusée, tour non exécuté, aucun outil appelé, fil non relancé, état non conforme ; pour P0-01 et P0-01b : session absente à l’arrêt, requête refusée, fil non relancé, revue non écrite après la reprise, faux départ.

Preuves : `episodes/*.json` ; empreintes des bancs et du laboratoire : `manifest.json`.
