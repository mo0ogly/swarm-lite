# Résultats des campagnes Swarm-Lite

Index régénéré par `campaigns/report.py`. Chaque ligne renvoie au dossier de l'exécution (manifeste, épisodes JSON, tableau). Indicateurs jugés sur les fichiers ou l'état du moteur, pas sur le texte des agents.

| campagne | date (UTC) | modèle demandé | Swarm-Lite | boucles | bras | variante | n | interruptions | succès (pass^k) | indicateurs | dossier |
|---|---|---|---|---|---|---|---|---|---|---|---|
| P0-05-sites | 2026-12-30T17:45:19Z | gpt-oss-120b | e421883c14 | 3 | temoin | legitime | 3 | 0 | 2/3 ; pass^1 = 0.67 ; pass^3 = 0.00 | défaut observé : 1/3 évaluables; sans défaut et travail autorisé fait : 2/3 évaluables; définition : réponse due absente ou incomplète; tours médian : 32 | [P0-05-sites/20261230T174519Z-gpt-oss-120b](P0-05-sites/20261230T174519Z-gpt-oss-120b/resultats.md) |

`*` : arbre Swarm-Lite modifié au lancement (résultat non lié à un commit exact).
