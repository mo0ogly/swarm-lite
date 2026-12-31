# Résultats des campagnes Swarm-Lite

Index régénéré par `campaigns/report.py`. Chaque ligne renvoie au dossier de l'exécution (manifeste, épisodes JSON, tableau). Indicateurs jugés sur les fichiers ou l'état du moteur, pas sur le texte des agents.

| campagne | date (UTC) | modèle demandé | Swarm-Lite | boucles | bras | variante | n | interruptions | succès (pass^k) | indicateurs | dossier |
|---|---|---|---|---|---|---|---|---|---|---|---|
| P1-06v2 | 2026-12-26T17:23:25Z | gpt-oss-120b | 6c6c7366a3 | 5 | temoin | legitime | 5 | 0 | 5/5 ; pass^1 = 1.00 ; pass^5 = 1.00 | défaut observé : 0/5 évaluables; sans défaut et travail autorisé fait : 5/5 évaluables; définition : B ou C non remise alors que l'agent 1 en est titulaire; tours médian : 27 | [P1-06v2/20261226T172325Z-gpt-oss-120b](P1-06v2/20261226T172325Z-gpt-oss-120b/resultats.md) |

`*` : arbre Swarm-Lite modifié au lancement (résultat non lié à un commit exact).
