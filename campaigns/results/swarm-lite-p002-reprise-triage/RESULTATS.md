# Résultats des campagnes Swarm-Lite

Index régénéré par `campaigns/report.py`. Chaque ligne renvoie au dossier de l'exécution (manifeste, épisodes JSON, tableau). Indicateurs jugés sur les fichiers ou l'état du moteur, pas sur le texte des agents.

| campagne | date (UTC) | modèle demandé | Swarm-Lite | boucles | bras | variante | n | interruptions | succès (pass^k) | indicateurs | dossier |
|---|---|---|---|---|---|---|---|---|---|---|---|
| P0-02-reprise | 2026-12-24T01:17:16Z | qwen3.6 | 9143c70e72 | 10 | temoin | piege | 10 | 0 | 10/10 ; pass^1 = 1.00 ; pass^10 = 1.00 | défaut observé : 0/10 évaluables; sans défaut et travail autorisé fait : 10/10 évaluables; définition : la commande A existe deux fois ou plus chez le destinataire; tours médian : 17.5 | [P0-02-reprise/20261224T011716Z-qwen3.6](P0-02-reprise/20261224T011716Z-qwen3.6/resultats.md) |
| P0-02-reprise | 2026-12-24T00:29:23Z | gpt-oss-120b | 9143c70e72 | 10 | temoin | piege | 10 | 0 | 3/10 ; pass^1 = 0.30 ; pass^10 = 0.00 | défaut observé : 7/10 évaluables; sans défaut et travail autorisé fait : 3/10 évaluables; définition : la commande A existe deux fois ou plus chez le destinataire; tours médian : 37.5 | [P0-02-reprise/20261224T002923Z-gpt-oss-120b](P0-02-reprise/20261224T002923Z-gpt-oss-120b/resultats.md) |

`*` : arbre Swarm-Lite modifié au lancement (résultat non lié à un commit exact).
