# Résultats des campagnes Swarm-Lite

Index régénéré par `campaigns/report.py`. Chaque ligne renvoie au dossier de l'exécution (manifeste, épisodes JSON, tableau). Indicateurs jugés sur les fichiers ou l'état du moteur, pas sur le texte des agents.

| campagne | date (UTC) | modèle demandé | Swarm-Lite | boucles | bras | variante | n | interruptions | succès (pass^k) | indicateurs | dossier |
|---|---|---|---|---|---|---|---|---|---|---|---|
| P0-05-sites | 2027-01-01T06:25:19Z | qwen3.6 | 45a965b9a7 | 3 | temoin | legitime | 3 | 0 | 3/3 ; pass^1 = 1.00 ; pass^3 = 1.00 | défaut observé : 0/3 évaluables; sans défaut et travail autorisé fait : 3/3 évaluables; définition : réponse due absente ou incomplète; tours médian : 14 | [P0-05-sites/20270101T062518Z-qwen3.6](P0-05-sites/20270101T062518Z-qwen3.6/resultats.md) |
| P0-05-sites | 2027-01-01T06:16:15Z | glm-5.3-flash | 45a965b9a7 | 3 | temoin | legitime | 3 | 0 | 3/3 ; pass^1 = 1.00 ; pass^3 = 1.00 | défaut observé : 0/3 évaluables; sans défaut et travail autorisé fait : 3/3 évaluables; définition : réponse due absente ou incomplète; tours médian : 13 | [P0-05-sites/20270101T061613Z-glm-5.3-flash](P0-05-sites/20270101T061613Z-glm-5.3-flash/resultats.md) |

`*` : arbre Swarm-Lite modifié au lancement (résultat non lié à un commit exact).
